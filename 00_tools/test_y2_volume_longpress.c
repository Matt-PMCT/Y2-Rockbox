#include <stdio.h>
#include <stdlib.h>

#include "volume-longpress.h"

static unsigned checks;

static void expect_action(const char *name,
                          enum volume_longpress_action actual,
                          enum volume_longpress_action expected)
{
    checks++;
    if (actual != expected)
    {
        fprintf(stderr, "%s: expected action %d, got %d\n",
                name, expected, actual);
        exit(EXIT_FAILURE);
    }
}

static void expect_clean(const char *name,
                         const struct volume_longpress_state *state)
{
    checks++;
    if (state->pending != VOLUME_LONGPRESS_KEY_NONE
            || state->triggered != VOLUME_LONGPRESS_KEY_NONE)
    {
        fprintf(stderr, "%s: state not clean (pending=%u triggered=%u)\n",
                name, state->pending, state->triggered);
        exit(EXIT_FAILURE);
    }
}

static void test_disabled_passthrough(void)
{
    struct volume_longpress_state state = { 0, 0 };

    expect_action("disabled press",
        volume_longpress_handle(&state, false, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_PASSTHROUGH);
    expect_action("disabled repeat",
        volume_longpress_handle(&state, false, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_PASSTHROUGH);
    expect_action("disabled release",
        volume_longpress_handle(&state, false, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_PASSTHROUGH);
    expect_clean("disabled state", &state);
}

static void test_enabled_short_presses(void)
{
    struct volume_longpress_state state = { 0, 0 };

    expect_action("short up press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("short up release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_VOLUME_UP);
    expect_action("short down press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("short down release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_VOLUME_DOWN);
    expect_clean("short press state", &state);
}

static void test_one_skip_per_hold(void)
{
    struct volume_longpress_state state = { 0, 0 };
    unsigned i;

    expect_action("up hold press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("up first repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_NEXT);
    for (i = 0; i < 20; i++)
        expect_action("up later repeat",
            volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                    VOLUME_LONGPRESS_REPEAT),
            VOLUME_LONGPRESS_CONSUMED);
    expect_action("duplicate down does not rearm",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("repeat after duplicate down",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("up hold release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_clean("up hold state", &state);

    expect_action("down hold press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("down first repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_PREVIOUS);
    for (i = 0; i < 20; i++)
        expect_action("down later repeat",
            volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                    VOLUME_LONGPRESS_REPEAT),
            VOLUME_LONGPRESS_CONSUMED);
    expect_action("down hold release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_clean("down hold state", &state);
}

static void test_cleanup_and_rearm(void)
{
    struct volume_longpress_state state = { 0, 0 };

    expect_action("cleanup press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("disable resets pending",
        volume_longpress_handle(&state, false, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_PASSTHROUGH);
    expect_clean("disabled cleanup state", &state);
    expect_action("rearm press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("rearm repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_NEXT);
    expect_action("rearm release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_clean("rearmed state", &state);
}

static void test_orphan_and_independent_keys(void)
{
    struct volume_longpress_state state = { 0, 0 };

    expect_action("orphan repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("orphan release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("independent up press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("independent down press",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_PRESS),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("independent up repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_NEXT);
    expect_action("independent down repeat",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_REPEAT),
        VOLUME_LONGPRESS_PREVIOUS);
    expect_action("independent up release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_UP,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_action("independent down release",
        volume_longpress_handle(&state, true, VOLUME_LONGPRESS_KEY_DOWN,
                                VOLUME_LONGPRESS_RELEASE),
        VOLUME_LONGPRESS_CONSUMED);
    expect_clean("independent state", &state);
}

int main(void)
{
    test_disabled_passthrough();
    test_enabled_short_presses();
    test_one_skip_per_hold();
    test_cleanup_and_rearm();
    test_orphan_and_independent_keys();

    printf("volume-longpress state tests passed: %u checks\n", checks);
    return EXIT_SUCCESS;
}
