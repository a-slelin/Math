package a.slelin.work.math.security.transposition;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

@DisplayName("Ручное решение, вариант 2")
class CheckTests {
    private static final Grille GRILLE = new Grille(4, List.of(
            new Grille.Cell(1, 4), new Grille.Cell(2, 1),
            new Grille.Cell(3, 1), new Grille.Cell(3, 3)));

    @Test
    void scytaleEncrypt() {
        assertEquals("ОАЙЕГЯТВОТОЪПЛТСДЪРЯЧЕНЪ", Algorithm.scytale("ОТПРАВЛЯЙ ОТЧЕТ СЕГОДНЯ", 4, false));
    }

    @Test
    void scytaleDecrypt() {
        assertEquals("ТАЙНАЗАПИСАНАВТЕТРАДИ", Algorithm.scytale("ТПТАИ ЕЙСТН АРАНА ЗАДАВ И", 7, true));
    }

    @Test
    void railEncrypt() {
        assertEquals("ПАБЕТНАУРСОККЕВВ", Algorithm.railFence("ПЕРЕСТАНОВКА БУКВ", 4, false));
    }

    @Test
    void railDecrypt() {
        assertEquals("ПОСЫЛКАПРИБЫЛАВПОРТ", Algorithm.railFence("ПЛРЛО ОЫКПИ ЫАПРС АБВТ", 3, true));
    }

    @Test
    void columnarEncrypt() {
        assertEquals("ПЛРЛЕОКИАРСАБВАЫПЫЧЪ", Algorithm.columnar("ПОСЫЛКА ПРИБЫЛА ВЧЕРА", "МОСТ", false));
    }

    @Test
    void columnarDecrypt() {
        assertEquals("ОБРАТИТЕВНИМАНИЕНАКЛЮЧ", Algorithm.columnar("ТНИЛЪ ОИИЕЮ БТМНЧ АВНКЪ РЕААЪ", "ВЕСНА", true));
    }

    @Test
    void grilleEncrypt() {
        assertEquals("АЕБЖДВЛОУЯТКЗАЪУ", GRILLE.apply("ЖДУ ТЕБЯ У ВОКЗАЛА", false));
    }

    @Test
    void grilleDecrypt() {
        assertEquals("СРОЧНОЖДЕМОТВЕТА", GRILLE.apply("ВНОС РЕЕМ ОЖЧО ТТАД", true));
    }

    @Test
    void unknownScytaleWidth() {
        assertEquals("ПЕРЕХОДИМКРЕЗЕРВНОМУПЛАНУ",
                Algorithm.scytale("ПДЗМУ ЕИЕУЪ РМРПЪ ЕКВЛЪ ХРНАЪ ОЕОНЪ", 6, true));
    }
}
