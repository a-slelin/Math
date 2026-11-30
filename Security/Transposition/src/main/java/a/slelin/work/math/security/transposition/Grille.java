package a.slelin.work.math.security.transposition;

import java.util.Arrays;
import java.util.List;

/** Порядок обхода клеток, общий для шифрования и расшифровки всех блоков. */
final class Grille {
    /** Координаты отсчитываются от единицы, как в условии. */
    record Cell(int row, int col) {
        Cell rotate(int size) {
            return new Cell(col, size + 1 - row);
        }
    }

    private final int[] order;

    Grille(int size, List<Cell> holes) {
        if (size <= 0 || size % 2 != 0 || (long) size * size > Integer.MAX_VALUE) {
            throw new IllegalArgumentException("Введите положительный чётный порядок решётки допустимого размера.");
        }
        int area = size * size;
        if (holes.size() != area / 4) {
            throw new IllegalArgumentException("Число отверстий должно равняться " + area / 4 + ".");
        }

        order = new int[area];
        boolean[] seen = new boolean[area];
        int offset = 0;
        for (Cell cell : holes) {
            if (cell.row < 1 || cell.row > size || cell.col < 1 || cell.col > size) {
                throw new IllegalArgumentException("Отверстие за границей решётки: " + cell.row + "," + cell.col);
            }
            Cell current = cell;
            for (int turn = 0; turn < 4; turn++) {
                int index = (current.row - 1) * size + current.col - 1;
                if (seen[index]) {
                    throw new IllegalArgumentException("Клетка открывается дважды: " + current.row + "," + current.col);
                }
                seen[index] = true;
                order[turn * holes.size() + offset] = index;
                current = current.rotate(size);
            }
            offset++;
        }
        // В каждом положении читаем по строкам независимо от порядка ввода отверстий.
        for (int start = 0; start < area; start += holes.size()) {
            Arrays.sort(order, start, start + holes.size());
        }
    }

    String apply(String input, boolean decrypt) {
        String text = Util.normalize(input);
        if (decrypt) {
            Util.requireMultiple(text, order.length);
        } else {
            text = Util.pad(text, order.length);
        }
        char[] result = new char[text.length()];
        for (int block = 0; block < text.length(); block += order.length) {
            for (int i = 0; i < order.length; i++) {
                int cell = block + order[i];
                if (decrypt) {
                    result[block + i] = text.charAt(cell);
                } else {
                    result[cell] = text.charAt(block + i);
                }
            }
        }
        String output = new String(result);
        return decrypt ? Util.unpad(output) : output;
    }
}
