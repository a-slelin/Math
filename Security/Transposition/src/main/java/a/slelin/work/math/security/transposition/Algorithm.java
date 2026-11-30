package a.slelin.work.math.security.transposition;

import java.util.Comparator;
import java.util.stream.IntStream;

/** Табличные перестановки и запись зигзагом. */
final class Algorithm {
    private Algorithm() {
    }

    static String scytale(String input, int width, boolean decrypt) {
        if (width < 1) {
            throw new IllegalArgumentException("Ширина таблицы должна быть положительной.");
        }
        return columns(input, width, null, decrypt);
    }

    static String columnar(String input, String keyword, boolean decrypt) {
        String key = Util.normalize(keyword);
        if (key.isEmpty()) {
            throw new IllegalArgumentException("Ключ должен содержать хотя бы одну русскую букву.");
        }
        // При равных буквах первым читаем столбец, который левее в исходном ключе.
        int[] order = IntStream.range(0, key.length()).boxed()
                .sorted(Comparator.comparingInt((Integer col) -> key.charAt(col)).thenComparingInt(col -> col))
                .mapToInt(Integer::intValue).toArray();
        return columns(input, key.length(), order, decrypt);
    }

    private static String columns(String input, int width, int[] order, boolean decrypt) {
        String text = Util.normalize(input);
        if (decrypt) {
            Util.requireMultiple(text, width);
        } else {
            text = Util.pad(text, width);
        }
        if (text.isEmpty()) {
            return text;
        }
        int height = text.length() / width;
        char[] result = new char[text.length()];
        for (int rank = 0; rank < width; rank++) {
            int col = order == null ? rank : order[rank];
            for (int row = 0; row < height; row++) {
                int plain = row * width + col;
                int cipher = rank * height + row;
                if (decrypt) {
                    result[plain] = text.charAt(cipher);
                } else {
                    result[cipher] = text.charAt(plain);
                }
            }
        }
        String output = new String(result);
        return decrypt ? Util.unpad(output) : output;
    }

    static String railFence(String input, int rails, boolean decrypt) {
        if (rails < 2) {
            throw new IllegalArgumentException("Нужно хотя бы два рельса.");
        }
        String text = Util.normalize(input);
        if (rails >= text.length()) {
            return text;
        }

        // Сначала считаем посещения рельсов. Частичные суммы дают начала рельсов в шифротексте.
        int[] next = new int[rails];
        for (int i = 0; i < text.length(); i++) {
            next[railAt(i, rails)]++;
        }
        int start = 0;
        for (int r = 0; r < rails; r++) {
            int length = next[r];
            next[r] = start;
            start += length;
        }

        char[] result = new char[text.length()];
        for (int plain = 0; plain < text.length(); plain++) {
            int cipher = next[railAt(plain, rails)]++;
            if (decrypt) {
                result[plain] = text.charAt(cipher);
            } else {
                result[cipher] = text.charAt(plain);
            }
        }
        return new String(result);
    }

    private static int railAt(int position, int rails) {
        long period = 2L * (rails - 1);
        long phase = position % period;
        return (int) Math.min(phase, period - phase);
    }
}
