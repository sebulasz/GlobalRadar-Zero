# GlobalRadar Zero
Python 3, bez dodatkowych bibliotek. Publiczne repozytorium GitHub, standardowy runner Linux, Telegram. Harmonogram co godzinę (17 minuta UTC). Maksymalnie 12 nagłówków na przebieg, 2 na źródło. Pierwszy przebieg wysyła aktualne pozycje RSS, kolejne pomijają identyczne znormalizowane nagłówki. Nie weryfikuje faktów, nie tłumaczy i nie kopiuje artykułów. Linki prowadzą do źródeł lub agregatora.

## Instalacja na iPadzie
1. W Telegramie otwórz @BotFather, wpisz /newbot, wybierz nazwę i unikalny username kończący się na bot. Zachowaj token prywatnie.
2. Utwórz kanał Telegram (publiczny z nazwą @username albo prywatny). Dodaj bota jako administratora z prawem publikowania. Dla publicznego kanału CHAT_ID to @username. Dla prywatnego potrzebny jest numeryczny identyfikator; najprościej zacząć od publicznego kanału testowego.
3. Na github.com/new utwórz publiczne repozytorium GlobalRadar-Zero z README. W Safari można włączyć wersję komputerową witryny.
4. Rozpakuj ZIP w Plikach. W repozytorium dodaj bot.py, feeds.json, state.json i opcjonalnie README.md. Ukryty katalog .github może nie być widoczny: użyj Add file > Create new file i wpisz .github/workflows/radar.yml, wklej zawartość pliku radar-workflow.txt z paczki, zatwierdź Commit changes.
5. Settings > Secrets and variables > Actions > New repository secret: TELEGRAM_BOT_TOKEN oraz TELEGRAM_CHAT_ID. Nie zapisuj tokenu w kodzie.
6. Settings > Actions > General: zezwól na Actions i zapis repozytorium, jeśli ustawienia tego wymagają.
7. Actions > GlobalRadar Zero > Run workflow > Run workflow. Sprawdź log i Telegram.
8. Aby ograniczyć wiadomości zmień max_messages i max_per_feed w feeds.json. Aby zatrzymać bota, wyłącz workflow w Actions.

Publiczne repozytorium i standardowy runner są wybrane dla uniknięcia opłat za minuty. Harmonogram nie gwarantuje punktualności, GitHub może wyłączyć go po okresie braku aktywności. Źródła RSS mogą zmienić adresy lub zasady. Przed komercyjną publikacją sprawdź warunki źródeł i prawa do treści. Nie udostępniaj tokenu. Jeśli wycieknie, unieważnij go w BotFather.
