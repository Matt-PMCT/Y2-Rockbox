/*
 * Y2 screen-off volume hold monitor.
 *
 * Android 4.4 consumes screen-off volume keys before Rockbox sees them and
 * emits only one music-volume change for a held key.  The MTK keypad still
 * exposes a DOWN and UP pair on /dev/input/event0, so this root-owned helper
 * times that pair without EVIOCGRAB and signals Rockbox once per genuine hold.
 */

#include <errno.h>
#include <fcntl.h>
#include <linux/input.h>
#include <poll.h>
#include <signal.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/file.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

#define INPUT_PATH "/dev/input/event0"
#define EXPECTED_INPUT_NAME "mtk-kpd"
#define LOCK_PATH "/data/local/tmp/y2_volume_hold.lock"
#define ACTION "org.rockbox.action.Y2_SLEEP_VOLUME_HOLD"
#define PACKAGE "org.rockbox"
#define HOLD_MS 650LL

static int log_fd = -1;

static long long monotonic_ms(void)
{
    struct timespec value;
    if (clock_gettime(CLOCK_MONOTONIC, &value) != 0)
        return 0;
    return (long long)value.tv_sec * 1000LL + value.tv_nsec / 1000000LL;
}

static long long input_event_us(const struct input_event *event)
{
    return (long long)event->time.tv_sec * 1000000LL + event->time.tv_usec;
}

static void log_line(const char *format, ...)
{
    char line[512];
    va_list args;
    int length;

    if (log_fd < 0)
        return;
    va_start(args, format);
    length = vsnprintf(line, sizeof(line), format, args);
    va_end(args);
    if (length < 0)
        return;
    if ((size_t)length >= sizeof(line))
        length = sizeof(line) - 1;
    (void)write(log_fd, line, (size_t)length);
    (void)write(log_fd, "\n", 1);
}

static bool valid_boot_id(const char *value)
{
    size_t index;
    if (value == NULL || strlen(value) < 8 || strlen(value) > 64)
        return false;
    for (index = 0; value[index] != '\0'; ++index) {
        char c = value[index];
        if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || c == '-'))
            return false;
    }
    return true;
}

static void emit_hold_signal(int input_code, const char *boot_id)
{
    pid_t child;
    const char *keycode = input_code == KEY_VOLUMEUP ? "24" : "25";

    child = fork();
    if (child < 0) {
        log_line("VolumeHold:signal fork failed errno=%d", errno);
        return;
    }
    if (child == 0) {
        execl("/system/bin/am", "am", "broadcast", "--user", "0",
              "-a", ACTION, "-p", PACKAGE,
              "--ei", "keycode", keycode,
              "--es", "boot_id", boot_id, (char *)NULL);
        _exit(127);
    }
    log_line("VolumeHold:signal keycode=%s child=%ld", keycode, (long)child);
}

static int open_expected_input(void)
{
    char name[80];
    int fd = open(INPUT_PATH, O_RDONLY | O_CLOEXEC);
    if (fd < 0)
        return -1;
    memset(name, 0, sizeof(name));
    if (ioctl(fd, EVIOCGNAME(sizeof(name) - 1), name) < 0
            || strcmp(name, EXPECTED_INPUT_NAME) != 0) {
        log_line("VolumeHold:wrong input path=%s name=%s errno=%d",
                 INPUT_PATH, name, errno);
        close(fd);
        errno = ENODEV;
        return -1;
    }
    return fd;
}

static int daemonize_and_lock(void)
{
    pid_t child;
    int null_fd;
    int lock_fd;

    child = fork();
    if (child < 0)
        return -1;
    if (child > 0)
        _exit(0);
    if (setsid() < 0)
        return -1;
    child = fork();
    if (child < 0)
        return -1;
    if (child > 0)
        _exit(0);

    umask(077);
    lock_fd = open(LOCK_PATH, O_RDWR | O_CREAT | O_CLOEXEC, 0600);
    if (lock_fd < 0 || flock(lock_fd, LOCK_EX | LOCK_NB) != 0)
        return -1;
    if (ftruncate(lock_fd, 0) == 0) {
        char pid_text[32];
        int pid_length = snprintf(pid_text, sizeof(pid_text),
                                  "%ld\n", (long)getpid());
        if (pid_length > 0)
            (void)write(lock_fd, pid_text, (size_t)pid_length);
    }

    null_fd = open("/dev/null", O_RDWR);
    if (null_fd >= 0) {
        dup2(null_fd, STDIN_FILENO);
        dup2(null_fd, STDOUT_FILENO);
        dup2(null_fd, STDERR_FILENO);
        if (null_fd > STDERR_FILENO)
            close(null_fd);
    }
    signal(SIGCHLD, SIG_IGN);
    return lock_fd;
}

int main(int argc, char **argv)
{
    int lock_fd;
    int input_fd = -1;
    int active_code = 0;
    bool dispatched = false;
    long long down_monotonic_ms = 0;
    long long down_input_us = 0;
    const char *boot_id;
    const char *log_path;

    if (argc != 3 || !valid_boot_id(argv[1]))
        return 2;
    boot_id = argv[1];
    log_path = argv[2];

    lock_fd = daemonize_and_lock();
    if (lock_fd < 0)
        return 3;
    log_fd = open(log_path, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0644);
    log_line("VolumeHold:started build=beta2-p12-v3 boot_id=%s hold_ms=%lld",
             boot_id, HOLD_MS);

    for (;;) {
        struct pollfd descriptor;
        struct input_event events[16];
        long long now;
        int timeout = -1;
        int result;
        ssize_t bytes;
        size_t count;
        size_t index;

        if (input_fd < 0) {
            input_fd = open_expected_input();
            if (input_fd < 0) {
                log_line("VolumeHold:input unavailable errno=%d", errno);
                sleep(1);
                continue;
            }
            log_line("VolumeHold:input ready path=%s name=%s",
                     INPUT_PATH, EXPECTED_INPUT_NAME);
        }

        now = monotonic_ms();
        if (active_code != 0 && !dispatched) {
            long long remaining = HOLD_MS - (now - down_monotonic_ms);
            timeout = remaining <= 0 ? 0 : (remaining > 2000 ? 2000 : (int)remaining);
        }
        descriptor.fd = input_fd;
        descriptor.events = POLLIN;
        descriptor.revents = 0;
        result = poll(&descriptor, 1, timeout);
        if (result == 0 && active_code != 0 && !dispatched) {
            emit_hold_signal(active_code, boot_id);
            dispatched = true;
            continue;
        }
        if (result < 0) {
            if (errno == EINTR)
                continue;
            log_line("VolumeHold:poll failed errno=%d", errno);
            close(input_fd);
            input_fd = -1;
            active_code = 0;
            dispatched = false;
            continue;
        }
        if (!(descriptor.revents & POLLIN)) {
            if (descriptor.revents & (POLLERR | POLLHUP | POLLNVAL)) {
                log_line("VolumeHold:input lost revents=%d", descriptor.revents);
                close(input_fd);
                input_fd = -1;
                active_code = 0;
                dispatched = false;
            }
            continue;
        }

        bytes = read(input_fd, events, sizeof(events));
        if (bytes <= 0 || bytes % (ssize_t)sizeof(events[0]) != 0) {
            log_line("VolumeHold:read failed bytes=%ld errno=%d",
                     (long)bytes, errno);
            close(input_fd);
            input_fd = -1;
            active_code = 0;
            dispatched = false;
            continue;
        }
        count = (size_t)bytes / sizeof(events[0]);
        for (index = 0; index < count; ++index) {
            const struct input_event *event = &events[index];
            if (event->type != EV_KEY
                    || (event->code != KEY_VOLUMEUP
                            && event->code != KEY_VOLUMEDOWN))
                continue;
            if (event->value == 1 && active_code == 0) {
                active_code = event->code;
                dispatched = false;
                down_monotonic_ms = monotonic_ms();
                down_input_us = input_event_us(event);
                log_line("VolumeHold:down code=%d", active_code);
            } else if (event->value == 0 && event->code == active_code) {
                long long duration_us = input_event_us(event) - down_input_us;
                if (!dispatched && duration_us >= HOLD_MS * 1000LL) {
                    emit_hold_signal(active_code, boot_id);
                    dispatched = true;
                }
                log_line("VolumeHold:up code=%d duration_ms=%lld dispatched=%d",
                         active_code, duration_us / 1000LL, dispatched ? 1 : 0);
                active_code = 0;
                dispatched = false;
                down_monotonic_ms = 0;
                down_input_us = 0;
            }
        }
    }

    close(lock_fd);
    return 0;
}
