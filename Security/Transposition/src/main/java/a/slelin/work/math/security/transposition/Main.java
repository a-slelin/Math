package a.slelin.work.math.security.transposition;

import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Scanner;

/** Консольное меню лабораторной работы № 3. */
public class Main {
    static void main() {
        Charset charset = Charset.forName(System.getProperty("stdin.encoding", Charset.defaultCharset().name()));
        try (Scanner in = new Scanner(System.in, charset)) {
            menu(in);
        } catch (NoSuchElementException endOfInput) {
            // Завершение файла или Ctrl+D во время любого диалога.
            System.out.println();
        }
    }

    private static void menu(Scanner in) {
        boolean grouped = true;
        while (true) {
            System.out.println("""

                    === Шифры перестановки ===
                    1. Скитала
                    2. Железнодорожная изгородь
                    3. Вертикальная перестановка
                    4. Поворотная решётка Кардано
                    5. Подбор ширины Скиталы
                    6. Группировка шифротекста по пять букв (%s)
                    0. Выход""".formatted(grouped ? "вкл." : "выкл."));
            String choice = ask(in, "Выберите пункт");
            try {
                switch (choice) {
                    case "0" -> { return; }
                    case "1", "2", "3", "4" -> runCipher(in, choice, grouped);
                    case "5" -> listWidths(ask(in, "Шифротекст"));
                    case "6" -> grouped = !grouped;
                    default -> System.out.println("Нет такого пункта меню.");
                }
            } catch (IllegalArgumentException e) {
                System.out.println("Ошибка: " + e.getMessage());
            }
        }
    }

    private static void runCipher(Scanner in, String choice, boolean grouped) {
        boolean decrypt = switch (ask(in, "Режим (e — зашифровать, d — расшифровать)")) {
            case "e", "E" -> false;
            case "d", "D" -> true;
            default -> throw new IllegalArgumentException("Введите e или d.");
        };
        String text = ask(in, decrypt ? "Шифротекст" : "Открытый текст");
        String result = switch (choice) {
            case "1" -> Algorithm.scytale(text, integer(ask(in, "Ширина таблицы")), decrypt);
            case "2" -> Algorithm.railFence(text, integer(ask(in, "Число рельсов")), decrypt);
            case "3" -> Algorithm.columnar(text, ask(in, "Ключевое слово"), decrypt);
            case "4" -> readGrille(in).apply(text, decrypt);
            default -> throw new IllegalArgumentException("Неизвестный шифр.");
        };
        System.out.println(decrypt ? "Текст: " + result :
                "Шифротекст: " + (grouped ? Util.groupByFive(result) : result));
    }

    private static Grille readGrille(Scanner in) {
        int size = integer(ask(in, "Порядок решётки"));
        String line = ask(in, "Отверстия (строка,столбец через пробел)");
        List<Grille.Cell> holes = new ArrayList<>();
        for (String token : line.split("\\s+")) {
            String[] pair = token.split(",", -1);
            if (pair.length != 2) {
                throw new IllegalArgumentException("Ожидается пара строка,столбец, например 1,4.");
            }
            holes.add(new Grille.Cell(integer(pair[0]), integer(pair[1])));
        }
        return new Grille(size, holes);
    }

    private static void listWidths(String input) {
        String cipher = Util.normalize(input);
        if (cipher.isEmpty()) {
            throw new IllegalArgumentException("Введите шифротекст для подбора ширины.");
        }
        // При полном прямоугольнике ширина обязана делить длину шифротекста.
        for (int width = 1; width <= cipher.length(); width++) {
            if (cipher.length() % width == 0) {
                System.out.printf("k = %d: %s%n", width, Algorithm.scytale(cipher, width, true));
            }
        }
    }

    private static String ask(Scanner in, String prompt) {
        System.out.print(prompt + ": ");
        return in.nextLine().strip();
    }

    private static int integer(String value) {
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("Ожидается целое число, получено «" + value + "».");
        }
    }
}
