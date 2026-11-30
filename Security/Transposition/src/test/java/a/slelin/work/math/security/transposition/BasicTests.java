package a.slelin.work.math.security.transposition;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

@DisplayName("Самопроверка из раздела 4.4 и граничные случаи")
class BasicTests {
    // Исходная решётка из методички, координаты намеренно перечислены в другом порядке.
    private static final Grille GRILLE = new Grille(4, List.of(
            new Grille.Cell(2, 2), new Grille.Cell(1, 3),
            new Grille.Cell(1, 1), new Grille.Cell(1, 2)));

    @Test
    void scytaleExample() {
        assertEquals("ПСОБЕТВУРАККЕНАВ", Algorithm.scytale("ПЕРЕСТАНОВКА БУКВ", 4, false));
        assertEquals("ПЕРЕСТАНОВКАБУКВ", Algorithm.scytale("ПСОБЕТВУРАККЕНАВ", 4, true));
    }

    @Test
    void railExample() {
        assertEquals("ШЫЕНИИРПРСАОКФЕТВ", Algorithm.railFence("ШИФРЫ ПЕРЕСТАНОВКИ", 3, false));
        assertEquals("ШИФРЫПЕРЕСТАНОВКИ", Algorithm.railFence("ШЫЕНИИРПРСАОКФЕТВ", 3, true));
    }

    @Test
    void columnarExample() {
        String phrase = "ВСТРЕЧА В ПОЛДЕНЬ У МОСТА";
        String cipher = "СВНТЕЛМЪРОУЪВАЕСТПЬАЧДОЪ";
        assertEquals(cipher, Algorithm.columnar(phrase, "ПАРОЛЬ", false));
        assertEquals(Util.normalize(phrase), Algorithm.columnar(cipher, "ПАРОЛЬ", true));
    }

    @Test
    void grilleExample() {
        assertEquals("ВСТЕТРЧАРОМЕМСЯУ", GRILLE.apply("ВСТРЕЧАЕМСЯ УТРОМ", false));
        assertEquals("ВСТРЕЧАЕМСЯУТРОМ", GRILLE.apply("ВСТЕТРЧАРОМЕМСЯУ", true));
    }

    @Test
    void repeatedKeyLettersAreReadLeftToRight() {
        // У ключа БАБА столбцы читаются в порядке 2, 4, 1, 3.
        assertEquals("БЕДЗАИВЖ", Algorithm.columnar("АБВДИЕЖЗ", "баба", false));
        assertEquals("АБВДИЕЖЗ", Algorithm.columnar("БЕДЗАИВЖ", "БАБА", true));
    }

    @Test
    void textConventions() {
        assertEquals("ЕЖПОДЪЕМ", Util.normalize(" ёж, подъём! X7"));
        assertEquals("АБВГД ЕЖЗИК Л", Util.groupByFive("АБВГДЕЖЗИКЛ"));
        assertEquals("АБВГД", Util.groupByFive("АБВГД"));
        assertEquals("", Algorithm.scytale("?!", 4, false));
        assertEquals("", GRILLE.apply("", true));
    }

    @ParameterizedTest
    @ValueSource(ints = {2, 3, 4, 8, 9, Integer.MAX_VALUE})
    void railRoundTripPreservesFinalHardSign(int rails) {
        String phrase = "ПОДЪЕЗДЪ";
        assertEquals(phrase, Algorithm.railFence(Algorithm.railFence(phrase, rails, false), rails, true));
    }

    @Test
    void grilleStartsAgainAtEachBlock() {
        String block = "ВСТРЕЧАЕМСЯУТРОМ";
        String encrypted = "ВСТЕТРЧАРОМЕМСЯУ";
        assertEquals(encrypted.repeat(2), GRILLE.apply(block.repeat(2), false));
        String phrase = "А".repeat(15) + "Ъ" + block + "ЕЖ";
        String cipher = GRILLE.apply(phrase, false);
        assertEquals(48, cipher.length());
        assertEquals(phrase, GRILLE.apply(cipher, true));
    }

    @Test
    void twoByTwoGrille() {
        Grille small = new Grille(2, List.of(new Grille.Cell(1, 1)));
        assertEquals("АБГВ", small.apply("АБВГ", false));
        assertEquals("АБВГ", small.apply("АБГВ", true));
    }

    @Test
    void invalidCipherLengths() {
        assertThrows(IllegalArgumentException.class, () -> Algorithm.scytale("АБВ", 2, true));
        assertThrows(IllegalArgumentException.class, () -> Algorithm.columnar("АБВ", "МОСТ", true));
        assertThrows(IllegalArgumentException.class, () -> GRILLE.apply("АБВ", true));
    }

    @Test
    void invalidKeys() {
        assertThrows(IllegalArgumentException.class, () -> Algorithm.scytale("А", 0, false));
        assertThrows(IllegalArgumentException.class, () -> Algorithm.railFence("А", 1, false));
        assertThrows(IllegalArgumentException.class, () -> Algorithm.columnar("А", "123", false));
    }

    @Test
    void invalidGrilles() {
        assertThrows(IllegalArgumentException.class, () -> new Grille(3, List.of()));
        assertThrows(IllegalArgumentException.class, () -> new Grille(4, List.of()));
        assertThrows(IllegalArgumentException.class, () -> new Grille(2, List.of(new Grille.Cell(0, 1))));
        var error = assertThrows(IllegalArgumentException.class, () -> new Grille(4, List.of(
                new Grille.Cell(1, 1), new Grille.Cell(1, 4), new Grille.Cell(2, 2), new Grille.Cell(2, 3))));
        assertTrue(error.getMessage().contains("дважды"));
    }
}
