# Toksykologia po ludzku

Siedem wykładów z toksykologii opisanych prostym językiem — ze streszczeniem w 30 sekund, listą rzeczy podkreślanych na wykładzie (⭐), pytaniami kontrolnymi (🧠) i pytaniami z zaliczeń z lat poprzednich (📝).

Każdy wykład ma osobną zakładkę **📝 Pytania z lat poprzednich** z pytaniami z zaliczeń 2024/2025, 2022, 2019 i 2016 oraz z działu „Egzamin”, przypisanymi do tematu danego wykładu — razem 212 pytań, z wariantami odpowiedzi, kluczem i komentarzem przy pozycjach spornych.

Wszystkie pytania są też na jednej stronie: [`pytania.html`](pytania.html), z filtrem po zestawie (roku zaliczenia), wykładzie i rodzaju pytania oraz z wyszukiwarką w treści (działa też bez polskich znaków — „zrenice” znajdzie „źrenice”). Można wejść od razu z filtrem: `pytania.html?w=3` zawęża do wykładu 3, `pytania.html?z=2016` — do zaliczenia z 2016.

Treść zakładek i całą stronę zbiorczą generuje `tools/build_pytania.py` z danych w `tools/pytania/w1.json` … `w7.json`; po zmianie danych wystarczy uruchomić `python tools/build_pytania.py`. Plik `pytania.html` jest generowany w całości — nie edytuj go ręcznie.

Strona startowa: [`index.html`](index.html) (po włączeniu GitHub Pages — adres repozytorium na `github.io`).

| # | Wykład | O czym |
|---|--------|--------|
| 1 | [Toksykologia ogólna](wyklad-1.html) | Wykład wprowadzający: czym jest toksykologia, czym różni się trucizna od toksyny i ksenobiotyku oraz jak mierzymy toksyczność (LD50, LC50, kategorie CLP). Daje słownik pojęć i trzy grupy czynników — zależne od trucizny, organizmu i środowiska — na których opiera się cała reszta kursu. |
| 2 | [Losy ksenobiotyków w organizmie](wyklad-2.html) | Co się dzieje z trucizną od momentu kontaktu z organizmem aż do jej usunięcia — czyli ADME: wchłanianie, dystrybucja, metabolizm i wydalanie. Bez tego nie da się zrozumieć, dlaczego ta sama substancja truje psa inaczej niż krowę i dlaczego jedno zatrucie mija w godzinę, a inne ciągnie się tygodniami. |
| 3 | [Metabolizm ksenobiotyków](wyklad-3.html) | Jak organizm przerabia trucizny i leki: faza I (funkcjonalizacja, cytochrom P450) i faza II (sprzęganie). Z tego wykładu wiadomo, skąd biorą się metabolity toksyczne, interakcje lekowe i dlaczego kot nie zniesie paracetamolu. |
| 4 | [Mechanizmy działania toksycznego](wyklad-4.html) | Jak trucizna krok po kroku dochodzi do komórki, co w niej psuje i dlaczego komórka umiera — cztery etapy działania toksycznego, trzy stany krytyczne komórki oraz różnica między apoptozą a nekrozą. |
| 5 | [Zatrucia roślinami u zwierząt](wyklad-5.html) | Przegląd roślin trujących dla psów, kotów, koni i przeżuwaczy: od dziko rosnących (pokrzyk, szczwół, szalej, naparstnica), przez chwasty w paszy i rośliny uprawne, po rośliny ogrodowe i doniczkowe. Dla każdej grupy: toksyna, mechanizm, objawy i dawki śmiertelne, które często pojawiają się na egzaminie. |
| 6 | [Podstawy toksykometrii](wyklad-6.html) | Jak zmierzyć, że coś jest trujące: LD50, NOAEL, LOAEL, ADI, MOS, HED i MRSD. Wykład pokazuje, skąd biorą się te liczby, jak wygląda kaskada badań na zwierzętach i jak przelicza się wyniki ze szczura na człowieka. |
| 7 | [Toksykologia środowiska](wyklad-7.html) | Wykład o tym, co zanieczyszcza powietrze, wodę i glebę — od pyłów zawieszonych i smogu, przez związki zaburzające gospodarkę hormonalną, po trwałe zanieczyszczenia organiczne (PCB, dioksyny, DDT). Pokazuje, jak te substancje wędrują przez środowisko i łańcuch pokarmowy aż do człowieka i zwierząt. |
