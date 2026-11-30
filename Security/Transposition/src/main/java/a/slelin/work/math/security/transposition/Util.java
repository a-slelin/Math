package a.slelin.work.math.security.transposition;

import java.util.Locale;
import java.util.StringJoiner;

/** Соглашения лабораторной работы о русском алфавите, заполнителе и записи шифротекста. */
final class Util {
    private Util() {
    }

    static String normalize(String input) {
        return input.toUpperCase(Locale.ROOT).replace('Ё', 'Е').replaceAll("[^А-Я]", "");
    }

    static String pad(String text, int width) {
        int missing = (width - text.length() % width) % width;
        return text + "Ъ".repeat(missing);
    }

    static void requireMultiple(String text, int width) {
        if (text.length() % width != 0) {
            throw new IllegalArgumentException("Длина шифротекста должна быть кратна " + width + ".");
        }
    }

    static String unpad(String text) {
        int end = text.length();
        while (end > 0 && text.charAt(end - 1) == 'Ъ') {
            end--;
        }
        return text.substring(0, end);
    }

    static String groupByFive(String text) {
        StringJoiner groups = new StringJoiner(" ");
        for (int start = 0; start < text.length(); start += 5) {
            groups.add(text.substring(start, Math.min(start + 5, text.length())));
        }
        return groups.toString();
    }
}
