package org.rockbox;

public final class TestY2SleepVolumeLongPress {
    private static int checks;

    private static void expect(boolean value, String label) {
        checks++;
        if (!value)
            throw new AssertionError(label);
    }

    public static void main(String[] args) {
        Y2SleepVolumeLongPress state = new Y2SleepVolumeLongPress();

        expect(state.onVolumeChange(0, 5, 6, true)
                == Y2SleepVolumeLongPress.PASS, "short up passes");
        expect(state.getBaseVolume() == 5, "short up base");

        state.reset();
        expect(state.onVolumeChange(0, 5, 6, true)
                == Y2SleepVolumeLongPress.PASS, "double first");
        expect(state.onVolumeChange(200, 6, 7, true)
                == Y2SleepVolumeLongPress.PASS, "quick double does not skip");

        state.reset();
        expect(state.onVolumeChange(0, 5, 6, true)
                == Y2SleepVolumeLongPress.PASS, "hold up initial");
        expect(state.onVolumeChange(500, 6, 7, true)
                == Y2SleepVolumeLongPress.PASS, "hold up first repeat");
        expect(state.onVolumeChange(600, 7, 8, true)
                == Y2SleepVolumeLongPress.SKIP_UP, "hold up skips");
        expect(state.getBaseVolume() == 5, "hold up restores initial volume");
        expect(state.onVolumeChange(700, 5, 6, true)
                == Y2SleepVolumeLongPress.SUPPRESS, "hold up later repeat suppressed");
        expect(state.onVolumeChange(1500, 5, 6, true)
                == Y2SleepVolumeLongPress.PASS, "new press rearms after quiet gap");

        state.reset();
        expect(state.onVolumeChange(0, 8, 7, true)
                == Y2SleepVolumeLongPress.PASS, "hold down initial");
        expect(state.onVolumeChange(500, 7, 6, true)
                == Y2SleepVolumeLongPress.PASS, "hold down first repeat");
        expect(state.onVolumeChange(610, 6, 5, true)
                == Y2SleepVolumeLongPress.SKIP_DOWN, "hold down skips");
        expect(state.getBaseVolume() == 8, "hold down restores initial volume");
        expect(state.onVolumeChange(720, 8, 7, true)
                == Y2SleepVolumeLongPress.SUPPRESS, "hold down later repeat suppressed");

        state.reset();
        expect(state.onVolumeChange(0, 5, 6, true)
                == Y2SleepVolumeLongPress.PASS, "direction initial");
        expect(state.onVolumeChange(400, 6, 5, true)
                == Y2SleepVolumeLongPress.PASS, "direction reversal rearms");
        expect(state.getBaseVolume() == 6, "direction reversal base");

        expect(state.onVolumeChange(500, 5, 4, false)
                == Y2SleepVolumeLongPress.PASS, "disabled passes");
        expect(state.getBaseVolume() == -1, "disabled resets");
        expect(state.onVolumeChange(600, 4, 4, true)
                == Y2SleepVolumeLongPress.PASS, "unchanged volume passes");
        expect(state.getBaseVolume() == -1, "unchanged volume resets");

        System.out.println("sleep-volume long-press tests passed: " + checks
                + " checks");
    }
}
