/*
 * Y2 Beta v1.2.0 time/date V1 privileged clock writer.
 *
 * Android's KitKat toolbox `date -s` discards the return value from the
 * ANDROID_ALARM_SET_RTC ioctl.  Its process can therefore exit successfully
 * even when neither the system clock nor the persistent RTC changed.  This
 * helper is called only by the current-boot root broker.  It validates the
 * complete local calendar value, performs the RTC-aware kernel write, and
 * returns success only after a live-clock readback is within four seconds.
 */

#include <errno.h>
#include <fcntl.h>
#include <linux/android_alarm.h>
#include <linux/rtc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

#define MAX_READBACK_DRIFT_SECONDS 4

static int two_digits(const char *value)
{
    return (value[0] - '0') * 10 + (value[1] - '0');
}

static int four_digits(const char *value)
{
    return two_digits(value) * 100 + two_digits(value + 2);
}

static int parse_local_time(const char *value, struct tm *requested,
                            time_t *epoch)
{
    size_t index;
    struct tm original;
    struct tm roundtrip;

    if (value == NULL || strlen(value) != 15 || value[8] != '.')
        return -1;
    for (index = 0; index < 15; ++index) {
        if (index == 8)
            continue;
        if (value[index] < '0' || value[index] > '9')
            return -1;
    }

    memset(requested, 0, sizeof(*requested));
    requested->tm_year = four_digits(value) - 1900;
    requested->tm_mon = two_digits(value + 4) - 1;
    requested->tm_mday = two_digits(value + 6);
    requested->tm_hour = two_digits(value + 9);
    requested->tm_min = two_digits(value + 11);
    requested->tm_sec = two_digits(value + 13);
    requested->tm_isdst = -1;
    original = *requested;

    *epoch = mktime(requested);
    if (*epoch == (time_t)-1 || localtime_r(epoch, &roundtrip) == NULL)
        return -1;
    if (roundtrip.tm_year != original.tm_year
            || roundtrip.tm_mon != original.tm_mon
            || roundtrip.tm_mday != original.tm_mday
            || roundtrip.tm_hour != original.tm_hour
            || roundtrip.tm_min != original.tm_min
            || roundtrip.tm_sec != original.tm_sec)
        return -1;
    return 0;
}

static int set_with_android_alarm(time_t epoch, int *saved_errno)
{
    struct timespec value;
    int descriptor = open("/dev/alarm", O_RDWR | O_CLOEXEC);
    int result;

    if (descriptor < 0) {
        *saved_errno = errno;
        return -1;
    }
    value.tv_sec = epoch;
    value.tv_nsec = 0;
    result = ioctl(descriptor, ANDROID_ALARM_SET_RTC, &value);
    *saved_errno = result == 0 ? 0 : errno;
    close(descriptor);
    return result;
}

static int set_with_rtc_fallback(time_t epoch, int *saved_errno)
{
    struct timeval system_value;
    struct tm utc;
    struct rtc_time rtc_value;
    int descriptor;

    system_value.tv_sec = epoch;
    system_value.tv_usec = 0;
    if (settimeofday(&system_value, NULL) != 0) {
        *saved_errno = errno;
        return -1;
    }
    if (gmtime_r(&epoch, &utc) == NULL) {
        *saved_errno = EINVAL;
        return -1;
    }
    memset(&rtc_value, 0, sizeof(rtc_value));
    rtc_value.tm_sec = utc.tm_sec;
    rtc_value.tm_min = utc.tm_min;
    rtc_value.tm_hour = utc.tm_hour;
    rtc_value.tm_mday = utc.tm_mday;
    rtc_value.tm_mon = utc.tm_mon;
    rtc_value.tm_year = utc.tm_year;
    rtc_value.tm_wday = utc.tm_wday;
    rtc_value.tm_yday = utc.tm_yday;
    rtc_value.tm_isdst = utc.tm_isdst;

    descriptor = open("/dev/rtc0", O_RDWR | O_CLOEXEC);
    if (descriptor < 0) {
        *saved_errno = errno;
        return -1;
    }
    if (ioctl(descriptor, RTC_SET_TIME, &rtc_value) != 0) {
        *saved_errno = errno;
        close(descriptor);
        return -1;
    }
    close(descriptor);
    *saved_errno = 0;
    return 0;
}

int main(int argc, char **argv)
{
    struct tm requested;
    time_t target;
    time_t actual;
    long long drift;
    int alarm_errno = 0;
    int fallback_errno = 0;
    const char *method = "android-alarm";

    tzset();
    if (argc != 2 || parse_local_time(argv[1], &requested, &target) != 0) {
        fprintf(stderr, "status=error stage=parse value=%s\n",
                argc > 1 ? argv[1] : "");
        return 2;
    }

    if (set_with_android_alarm(target, &alarm_errno) != 0) {
        method = "settimeofday-rtc0";
        if (set_with_rtc_fallback(target, &fallback_errno) != 0) {
            fprintf(stderr,
                    "status=error stage=write value=%s alarm_errno=%d fallback_errno=%d\n",
                    argv[1], alarm_errno, fallback_errno);
            return 3;
        }
    }

    actual = time(NULL);
    drift = (long long)actual - (long long)target;
    if (drift < 0)
        drift = -drift;
    if (drift > MAX_READBACK_DRIFT_SECONDS) {
        fprintf(stderr,
                "status=error stage=readback value=%s method=%s target_epoch=%lld actual_epoch=%lld drift_seconds=%lld\n",
                argv[1], method, (long long)target, (long long)actual, drift);
        return 4;
    }

    printf("status=ok value=%s method=%s target_epoch=%lld actual_epoch=%lld drift_seconds=%lld alarm_errno=%d\n",
           argv[1], method, (long long)target, (long long)actual, drift,
           alarm_errno);
    return 0;
}
