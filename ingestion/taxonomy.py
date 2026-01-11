import re

# ============================================
# MULTI-LANGUAGE TOPIC TAXONOMY
# ============================================
# Supported: en, fr, ar, es, de, it, ru, zh, pt, ja, nl, pl, tr, id, sv, ko, vi, uk, fa

TOPIC_KEYWORDS = {
    # ===================
    # BIOGRAPHY
    # ===================
    'biography': {
        'en': ['born', 'died', 'births', 'deaths', 'living people', 'biography', 'people', 'name', 'surname', 'family', 'marriage', 'children', 'spouse', 'early life', 'career', 'personal life', 'obituary', 'actor', 'actress', 'singer', 'writer', 'politician', 'player'],
        'fr': ['né', 'mort', 'naissance', 'décès', 'personnes vivantes', 'biographie', 'gens', 'nom', 'prénom', 'famille', 'mariage', 'enfants', 'époux', 'jeunesse', 'carrière', 'vie privée', 'nécrologie', 'acteur', 'actrice', 'chanteur', 'écrivain', 'politicien', 'joueur'],
        'ar': ['ولد', 'توفي', 'مواليد', 'وفيات', 'أشخاص أحياء', 'سيرة ذاتية', 'أشخاص', 'اسم', 'لقب', 'عائلة', 'زواج', 'أطفال', 'زوج', 'حياة مبكرة', 'مهنة', 'حياة شخصية', 'وفاة', 'ممثل', 'ممثلة', 'كاتب', 'سياسي', 'لاعب'],
        'es': ['nacido', 'fallecido', 'nacimientos', 'defunciones', 'personas vivas', 'biografía', 'gente', 'nombre', 'apellido', 'familia', 'matrimonio', 'hijos', 'esposo', 'vida temprana', 'carrera', 'vida personal', 'obituario', 'actor', 'actriz', 'cantante', 'escritor', 'político', 'jugador'],
        'de': ['geboren', 'gestorben', 'geburten', 'todesfälle', 'lebende personen', 'biografie', 'menschen', 'name', 'nachname', 'familie', 'heirat', 'kinder', 'ehepartner', 'frühes leben', 'karriere', 'privatleben', 'nachruf', 'schauspieler', 'sänger', 'autor', 'politiker', 'spieler'],
        'it': ['nato', 'morto', 'nascite', 'morti', 'persone viventi', 'biografia', 'persone', 'nome', 'cognome', 'famiglia', 'matrimonio', 'figli', 'coniuge', 'primi anni', 'carriera', 'vita privata', 'necrologio', 'attore', 'attrice', 'cantante', 'scrittore', 'politico', 'giocatore'],
        'ru': ['родился', 'умер', 'рождения', 'смерти', 'ныне живущие', 'биография', 'люди', 'имя', 'фамилия', 'семья', 'брак', 'дети', 'супруг', 'ранняя жизнь', 'карьера', 'личная жизнь', 'некролог', 'актер', 'актриса', 'певец', 'писатель', 'политик', 'игрок'],
        'zh': ['出生', '逝世', '出生', '死亡', '在世人物', '传记', '人物', '姓名', '姓氏', '家庭', '婚姻', '子女', '配偶', '早年', '职业', '个人生活', '讣告', '演员', '歌手', '作家', '政治家', '运动员'],
        'pt': ['nascido', 'morto', 'nascimento', 'morte', 'pessoas vivas', 'biografia', 'pessoas', 'nome', 'sobrenome', 'família', 'casamento', 'filhos', 'cônjuge', 'vida', 'carreira', 'vida pessoal', 'obituário', 'ator', 'atriz', 'cantor', 'escritor', 'político', 'jogador'],
        'ja': ['誕生', '死去', '生', '没', '存命人物', '伝記', '人物', '名前', '姓', '家族', '結婚', '子供', '配偶者', '生い立ち', '経歴', '私生活', '訃報', '俳優', '女優', '歌手', '作家', '政治家', '選手'],
        'nl': ['geboren', 'gestorven', 'geboorte', 'overlijden', 'levende personen', 'biografie', 'mensen', 'naam', 'achternaam', 'familie', 'huwelijk', 'kinderen', 'echtgenoot', 'vroege leven', 'carrière', 'persoonlijk leven', 'in memoriam', 'acteur', 'actrice', 'zanger', 'schrijver', 'politicus', 'speler'],
        'pl': ['urodzony', 'zmarły', 'urodzenia', 'zgony', 'żyjący ludzie', 'biografia', 'ludzie', 'imię', 'nazwisko', 'rodzina', 'małżeństwo', 'dzieci', 'małżonek', 'wczesne życie', 'kariera', 'życie prywatne', 'nekrolog', 'aktor', 'aktorka', 'piosenkarz', 'pisarz', 'polityk', 'gracz'],
        'tr': ['doğum', 'ölüm', 'doğanlar', 'ölenler', 'yaşayan insanlar', 'biyografi', 'insanlar', 'isim', 'soyisim', 'aile', 'evlilik', 'çocuklar', 'eş', 'erken yaşam', 'kariyer', 'özel hayat', 'vefat', 'oyuncu', 'aktris', 'şarkıcı', 'yazar', 'siyasetçi', 'oyuncu'],
        'id': ['lahir', 'meninggal', 'kelahiran', 'kematian', 'orang hidup', 'biografi', 'orang', 'nama', 'marga', 'keluarga', 'pernikahan', 'anak', 'pasangan', 'masa kecil', 'karier', 'kehidupan pribadi', 'obituari', 'aktor', 'aktris', 'penyanyi', 'penulis', 'politikus', 'pemain'],
        'sv': ['född', 'död', 'födelser', 'dödsfall', 'levande personer', 'biografi', 'människor', 'namn', 'efternamn', 'familj', 'äktenskap', 'barn', 'make', 'tidigt liv', 'karriär', 'privatliv', 'dödsruna', 'skådespelare', 'sångare', 'författare', 'politiker', 'spelare'],
        'ko': ['출생', '사망', '탄생', '죽음', '생존 인물', '전기', '사람', '이름', '성', '가족', '결혼', '자녀', '배우자', '초기 생애', '경력', '사생활', '부고', '배우', '가수', '작가', '정치인', '선수'],
        'vi': ['sinh', 'mất', 'ngaysinh', 'ngaymat', 'nguoidangsong', 'tieusu', 'connguoi', 'ten', 'ho', 'giadinh', 'honnhan', 'con', 'vochong', 'cuocdoi', 'sunghiep', 'canhan', 'caophó', 'dienvien', 'casi', 'nhavan', 'chinhtrigia', 'cauthu'],
        'uk': ['народився', 'помер', 'народження', 'смерть', 'живі люди', 'біографія', 'люди', 'ім\'я', 'прізвище', 'сім\'я', 'шлюб', 'діти', 'дружина', 'раннє життя', 'кар\'єра', 'особисте життя', 'некролог', 'актор', 'актриса', 'співак', 'письменник', 'політик', 'гравець'],
        'fa': ['تولد', 'مرگ', 'زادروز', 'درگذشت', 'افراد زنده', 'زندگینامه', 'مردم', 'نام', 'نام خانوادگی', 'خانواده', 'ازدواج', 'فرزندان', 'همسر', 'اوایل زندگی', 'شغل', 'زندگی شخصی', 'تسلیت', 'بازیگر', 'خواننده', 'نویسنده', 'سیاستمدار', 'بازیکن'],
        'he': ['נולד', 'נפטר', 'חיים', 'ביוגרפיה', 'אנשים', 'שם', 'משפחה', 'נישואים', 'ילדים', 'קריירה', 'שחקן', 'זמר', 'סופר', 'פוליטיקאי'],
        'ur': ['پیدائش', 'وفات', 'زندہ لوگ', 'سوانح عمری', 'لوگ', 'نام', 'خاندان', 'شادی', 'بچے', 'کیریئر', 'اداکار', 'گلوکار', 'مصنف', 'سیاستدان', 'کھلاڑی'],
        'en': ['born', 'died', 'births', 'deaths', 'living people', 'biography', 'people', 'name', 'surname', 'family', 'marriage', 'children', 'spouse', 'early life', 'career', 'personal life', 'obituary', 'actor', 'actress', 'singer', 'writer', 'politician', 'player', 'john', 'david', 'michael', 'james', 'robert', 'william', 'mary', 'maria', 'anna', 'joseph', 'thomas', 'charles', 'paul', 'daniel', 'mark', 'george', 'lisa', 'sarah', 'jessica', 'emily', 'jennifer', 'walter', 'peter', 'martin', 'andreas', 'stefan', 'christian', 'alexander', 'sergey', 'vladimir', 'ivan', 'mohamed', 'ahmed', 'ali', 'hassan', 'jose', 'antonio', 'carlos', 'juan', 'manuel', 'luis', 'hiroshi', 'takashi', 'kenji', 'wei', 'li', 'zhang', 'wang'],
    },

    # ===================
    # POLITICS
    # ===================
    'politics': {
        'en': ['president', 'minister', 'congress', 'senate', 'parliament', 'election', 'democracy', 'vote', 'republican', 'democrat', 'conservative', 'labour', 'socialist', 'communist', 'policy', 'law', 'diplomacy', 'un', 'eu', 'nato', 'biden', 'trump', 'putin', 'xi jinping', 'leader', 'government', 'campaign', 'party'],
        'fr': ['président', 'ministre', 'parlement', 'sénat', 'assemblée', 'élection', 'démocratie', 'vote', 'républicain', 'démocrate', 'socialiste', 'communiste', 'politique', 'loi', 'diplomatie', 'onu', 'ue', 'otan', 'macron', 'le pen', 'mélenchon', 'gouvernement'],
        'ar': ['رئيس', 'وزير', 'برلمان', 'مجلس', 'انتخابات', 'ديمقراطية', 'taswit', 'جمهوري', 'ديمقراطي', 'سياسة', 'قانون', 'دبلوماسية', 'الأمم المتحدة', 'الاتحاد الأوروبي', 'الناتو', 'حكومة', 'حزب', 'زعيم'],
        'es': ['presidente', 'ministro', 'congreso', 'senado', 'parlamento', 'elección', 'democracia', 'voto', 'partido', 'política', 'ley', 'diplomacia', 'onu', 'ue', 'nato', 'sánchez', 'gobierno'],
        'de': ['präsident', 'minister', 'bundestag', 'rat', 'parlament', 'wahl', 'demokratie', 'stimme', 'partei', 'politik', 'gesetz', 'diplomatie', 'uno', 'eu', 'nato', 'kanzler', 'regierung'],
        'it': ['presidente', 'ministro', 'parlamento', 'senato', 'camera', 'elezione', 'democrazia', 'voto', 'partito', 'politica', 'legge', 'diplomazia', 'onu', 'ue', 'nato', 'governo'],
        'ru': ['президент', 'министр', 'парламент', 'дума', 'сенат', 'выборы', 'демократия', 'голосование', 'партия', 'политика', 'закон', 'дипломатия', 'оон', 'ес', 'нато', 'путин', 'правительство'],
        'zh': ['总统', '主席', '总理', '部长', '议会', '国会', '选举', '民主', '投票', '政党', '政治', '法律', '外交', '联合国', '欧盟', '北约', '政府'],
        'pt': ['presidente', 'ministro', 'congresso', 'senado', 'parlamento', 'eleição', 'democracia', 'voto', 'partido', 'política', 'lei', 'diplomacia', 'onu', 'ue', 'nato', 'governo'],
        'ja': ['大統領', '大臣', '議会', '上院', '下院', '選挙', '民主主義', '投票', '共和党', '民主党', '政策', '法律', '外交', '国連', 'EU', 'NATO', '政府', '首相'],
        'nl': ['president', 'minister', 'congres', 'senaat', 'parlement', 'verkiezing', 'democratie', 'stem', 'partij', 'politiek', 'wet', 'diplomatie', 'vn', 'eu', 'navo', 'regering'],
        'pl': ['prezydent', 'minister', 'kongres', 'senat', 'parlament', 'wybory', 'demokracja', 'głosowanie', 'partia', 'polityka', 'prawo', 'dyplomacja', 'onz', 'ue', 'nato', 'rząd'],
        'tr': ['cumhurbaşkanı', 'bakan', 'kongre', 'senato', 'parlamento', 'seçim', 'demokrasi', 'oy', 'parti', 'siyaset', 'kanun', 'diplomasi', 'bm', 'ab', 'nato', 'hükümet'],
        'id': ['presiden', 'menteri', 'kongres', 'senat', 'parlemen', 'pemilihan', 'demokrasi', 'suara', 'partai', 'politik', 'hukum', 'iplomasi', 'pbb', 'uni eropa', 'nato', 'pemerintah'],
        'sv': ['president', 'minister', 'kongress', 'senat', 'parlament', 'val', 'demokrati', 'röst', 'parti', 'politik', 'lag', 'diplomati', 'fn', 'eu', 'nato', 'regering'],
        'ko': ['대통령', '장관', '국회', '상원', '의회', '선거', '민주주의', '투표', '정당', '정치', '법률', '외교', '유엔', '유럽연합', '나토', '정부'],
        'vi': ['tongthong', 'botruong', 'quochoi', 'thuongvien', 'nghivien', 'baucu', 'danchu', 'bophieu', 'dang', 'chinhtri', 'luat', 'ngoaigiao', 'lhq', 'eu', 'nato', 'chinhphu'],
        'uk': ['президент', 'міністр', 'конгрес', 'сенат', 'парламент', 'вибори', 'демократія', 'голосування', 'партія', 'політика', 'закон', 'дипломатія', 'оон', 'єс', 'нато', 'уряд'],
        'fa': ['رئیس جمهور', 'وزیر', 'کنگره', 'سنا', 'پارلمان', 'انتخابات', 'دموکراسی', 'رای', 'حزب', 'سیاست', 'قانون', 'دیپلماسی', 'سازمان ملل', 'اتحادیه اروپا', 'ناتو', 'دولت']
    },


    # ===================
    # SPORTS
    # ===================
    'sport_football': {
        'en': ['football', 'soccer', 'fifa', 'uefa', 'premier league', 'la liga', 'champions league', 'world cup', 'messi', 'ronaldo', 'mbappé', 'fc barcelona', 'real madrid', 'manchester', 'liverpool', 'arsenal', 'chelsea', 'bayern', 'psg', 'juventus', 'goal', 'penalty', 'striker', 'goalkeeper', 'midfielder', 'defender', 'referee'],
        'fr': ['football', 'foot', 'fifa', 'uefa', 'ligue 1', 'champions league', 'coupe du monde', 'but', 'gardien', 'attaquant', 'milieu', 'défenseur', 'pénalty', 'hors-jeu', 'om', 'psg', 'ol', 'équipe de france', 'arbitre', 'carton rouge'],
        'ar': ['كرة القدم', 'فيفا', 'دوري أبطال أوروبا', 'كأس العالم', 'ميسي', 'رونالدو', 'ريال مدريد', 'برشلونة', 'الدوري الإنجليزي', 'هدف', 'ركلة جزاء', 'حارس مرمى', 'مهاجم', 'مدافع', 'حكم', 'تسلل'],
        'es': ['fútbol', 'futbol', 'fifa', 'uefa', 'la liga', 'copa del rey', 'mundial', 'gol', 'delantero', 'portero', 'defensa', 'penalti', 'fuera de juego', 'barça', 'madrid', 'atlético', 'árbitro'],
        'de': ['fußball', 'bundesliga', 'dfb', 'wm', 'em', 'tor', 'elfmeter', 'abseits', 'torwart', 'stürmer', 'bayern münchen', 'bvb', 'dortmund', 'nationalmannschaft', 'schiedsrichter'],
        'it': ['calcio', 'serie a', 'scudetto', 'coppa italia', 'mondiali', 'gol', 'rigore', 'fuorigioco', 'portiere', 'attaccante', 'difensore', 'juventus', 'milan', 'inter', 'napoli', 'roma', 'arbitro'],
        'ru': ['футбол', 'фифа', 'уефа', 'чемпионат мира', 'гол', 'пенальти', 'вратарь', 'нападающий', 'защитник', 'спартак', 'зенит', 'цска', 'динамо', 'судья', 'офсайд'],
        'zh': ['足球', '国际足联', '欧冠', '世界杯', '梅西', 'C罗', '皇家马德里', '巴塞罗那', '英超', '进球', '点球', '守门员', '前锋', '后卫', '裁判', '越位'],
        'pt': ['futebol', 'bola', 'fifa', 'uefa', 'copa do mundo', 'gol', 'pênalti', 'goleiro', 'atacante', 'zagueiro', 'arbitro', 'flamengo', 'corinthians', 'palmeiras', 'seleção'],
        'ja': ['サッカー', 'フットボール', 'FIFA', 'ワールドカップ', 'Jリーグ', 'ゴール', 'PK', 'ゴールキーパー', 'ストライカー', 'オフサイド', 'サムライブルー', 'なでしこ'],
        'nl': ['voetbal', 'eredivisie', 'knvb', 'wk', 'ek', 'doelpunt', 'strafschop', 'buitenspel', 'doelman', 'spits', 'ajax', 'feyenoord', 'psv', 'oranje', 'scheidsrechter'],
        'pl': ['piłka nożna', 'futbol', 'ekstraklasa', 'mundial', 'gol', 'karny', 'bramkarz', 'napastnik', 'obrońca', 'lewandowski', 'reprezentacja', 'sędzia', 'spalony'],
        'tr': ['futbol', 'süper lig', 'dünya kupası', 'gol', 'penaltı', 'kaleci', 'forvet', 'defans', 'galatasaray', 'fenerbahçe', 'beşiktaş', 'hakem', 'ofsayt'],
        'id': ['sepak bola', 'bola', 'piala dunia', 'gol', 'penalti', 'kiper', 'penyerang', 'bek', 'wasit', 'liga 1', 'persija', 'persib', 'timnas'],
        'sv': ['fotboll', 'allsvenskan', 'vm', 'em', 'mål', 'straff', 'målvakt', 'anfallare', 'försvarare', 'landslaget', 'domare', 'offside'],
        'ko': ['축구', '월드컵', '프리미어리그', '손흥민', '골', '페널티', '골키퍼', '공격수', '수비수', '심판', '오프사이드', '국가대표'],
        'vi': ['bongda', 'worldcup', 'vleague', 'banthang', 'phatden', 'thumon', 'tiendao', 'hauve', 'trongtai', 'doituyen'],
        'uk': ['футбол', 'чемпіонат світу', 'гол', 'пенальті', 'воротар', 'нападник', 'захисник', 'динамо київ', 'шахтар', 'збірна', 'суддя', 'офсайд'],
        'fa': ['فوتبال', 'جام جهانی', 'لیگ برتر', 'گل', 'پنالتی', 'دروازه‌بان', 'مهاجم', 'مدافع', 'پرسپولیس', 'استقلال', 'تیم ملی', 'داور']
    },
    'sport_other': {
        'en': ['basketball', 'tennis', 'golf', 'cricket', 'rugby', 'volleyball', 'handball', 'badminton', 'baseball', 'hockey', 'f1', 'formula 1', 'boxing', 'mma', 'ufc', 'olympics', 'athlete', 'medal'],
        'fr': ['basket', 'tennis', 'golf', 'cricket', 'rugby', 'volleyball', 'handball', 'badminton', 'baseball', 'hockey', 'f1', 'boxe', 'judo', 'natation', 'cyclisme', 'olympique', 'médaille'],
        'ar': ['كرة السلة', 'تنس', 'غولف', 'كريكت', 'رجبي', 'كرة طائرة', 'كرة يد', 'سباحة', 'ألعاب قوى', 'فورمولا', 'ملاكمة', 'أولمبياد', 'ميدالية'],
        'es': ['baloncesto', 'tenis', 'golf', 'cricket', 'rugby', 'voleibol', 'balonmano', 'ciclismo', 'f1', 'boxeo', 'natación', 'olímpico', 'medalla'],
        'de': ['basketball', 'tennis', 'golf', 'cricket', 'rugby', 'volleyball', 'handball', 'eishockey', 'formel 1', 'boxen', 'olympia', 'medaille'],
        'it': ['pallacanestro', 'tennis', 'golf', 'cricket', 'rugby', 'pallavolo', 'pallamano', 'ciclismo', 'f1', 'pugilato', 'olimpiadi', 'medaglia'],
        'ru': ['баскетбол', 'теннис', 'гольф', 'крикет', 'регби', 'волейбол', 'гандбол', 'хоккей', 'формула-1', 'бокс', 'олимпиада', 'медаль'],
        'zh': ['篮球', '网球', '高尔夫', '板球', '橄榄球', '排球', '手球', '棒球', '冰球', 'F1', '拳击', '奥运会', '金牌'],
        'pt': ['basquete', 'tênis', 'golfe', 'críquete', 'rúgbi', 'vôlei', 'handebol', 'ciclismo', 'f1', 'boxe', 'natação', 'olimpíadas', 'medalha'],
        'ja': ['バスケットボール', 'テニス', 'ゴルフ', 'クリケット', 'ラグビー', 'バレーボール', 'ハンドボール', '野球', 'ホッケー', 'F1', 'ボクシング', 'オリンピック', 'メダル'],
        'nl': ['basketbal', 'tennis', 'golf', 'cricket', 'rugby', 'volleybal', 'handbal', 'wielrennen', 'formule 1', 'boksen', 'olympische spelen', 'medaille'],
        'pl': ['koszykówka', 'tenis', 'golf', 'krykiet', 'rugby', 'siatkówka', 'piłka ręczna', 'kolarstwo', 'f1', 'boks', 'igrzyska olimpijskie', 'medal'],
        'tr': ['basketbol', 'tenis', 'golf', 'kriket', 'ragbi', 'voleybol', 'hentbol', 'bisiklet', 'f1', 'boks', 'olimpiyat', 'madalya'],
        'id': ['bola basket', 'tenis', 'golf', 'kriket', 'rugbi', 'bola voli', 'bola tangan', 'bulu tangkis', 'f1', 'tinju', 'olimpiade', 'medali'],
        'sv': ['basket', 'tennis', 'golf', 'cricket', 'rugby', 'volleyboll', 'handboll', 'ishockey', 'formel 1', 'boxning', 'os', 'medalj'],
        'ko': ['농구', '테니스', '골프', '크리켓', '럭비', '배구', '핸드볼', '야구', '하키', 'F1', '복싱', '올림픽', '메달'],
        'vi': ['bongro', 'quanvot', 'golf', 'cricket', 'bongbauduc', 'bongchuyen', 'bongnem', 'caulong', 'f1', 'quyananh', 'olympic', 'huychuong'],
        'uk': ['баскетбол', 'теніс', 'гольф', 'крикет', 'регбі', 'волейбол', 'гандбол', 'хокей', 'формула-1', 'бокс', 'олімпіада', 'медаль'],
        'fa': ['بسکتبال', 'تنیس', 'گلف', 'کریکت', 'راگبی', 'والیبال', 'هندبال', 'بیسبال', 'هاکی', 'فرمول یک', 'بوکس', 'المپیک', 'مدال']
    },
    
    # ===================
    # SCIENCE & HEALTH
    # ===================
    'science': {
        'en': ['science', 'physics', 'chemistry', 'biology', 'space', 'nasa', 'astronomy', 'universe', 'planet', 'mars', 'moon', 'earth', 'environment', 'climate change', 'species', 'mathematics', 'algorithm', 'data', 'soyuz', 'apollo', 'spacex', 'iss'],
        'fr': ['science', 'physique', 'chimie', 'biologie', 'espace', 'astronomie', 'univers', 'planète', 'mars', 'lune', 'terre', 'environnement', 'climat', 'espèce', 'mathématiques', 'algorithme', 'données', 'soyouz'],
        'ar': ['علم', 'فيزياء', 'كيمياء', 'أحياء', 'فضاء', 'فلك', 'كون', 'كوكب', 'مريخ', 'قمر', 'أرض', 'بيئة', 'مناخ', 'رياضيات', 'خوارزمية'],
        'es': ['ciencia', 'física', 'química', 'biología', 'espacio', 'astronomía', 'universo', 'planeta', 'marte', 'luna', 'tierra', 'medio ambiente', 'clima', 'matemáticas', 'algoritmo'],
        'de': ['wissenschaft', 'physik', 'chemie', 'biologie', 'raumfahrt', 'astronomie', 'universum', 'planet', 'mars', 'mond', 'erde', 'umwelt', 'klima', 'mathematik', 'algorithmus'],
        'it': ['scienza', 'fisica', 'chimica', 'biologia', 'spazio', 'astronomia', 'universo', 'pianeta', 'marte', 'luna', 'terra', 'ambiente', 'clima', 'matematica', 'algoritmo'],
        'ru': ['наука', 'физика', 'химия', 'биология', 'космос', 'астрономия', 'вселенная', 'планета', 'марс', 'луна', 'земля', 'окружающая среда', 'климат', 'математика', 'алгоритм'],
        'zh': ['科学', '物理', '化学', '生物', '太空', '天文', '宇宙', '行星', '火星', '月球', '地球', '环境', '气候变化', '数学', '算法'],
        'pt': ['ciência', 'física', 'química', 'biologia', 'espaço', 'astronomia', 'universo', 'planeta', 'marte', 'lua', 'terra', 'ambiente', 'clima', 'matemática', 'algoritmo'],
        'ja': ['科学', '物理', '化学', '生物', '宇宙', '天文', '惑星', '火星', '月', '地球', '環境', '気候変動', '数学', 'アルゴリズム'],
        'nl': ['wetenschap', 'natuurkunde', 'scheikunde', 'biologie', 'ruimte', 'astronomie', 'universum', 'planeet', 'mars', 'maan', 'aarde', 'milieu', 'klimaat', 'wiskunde', 'algoritme'],
        'pl': ['nauka', 'fizyka', 'chemia', 'biologia', 'kosmos', 'astronomia', 'wszechświat', 'planeta', 'mars', 'księżyc', 'ziemia', 'środowisko', 'klimat', 'matematyka', 'algorytm'],
        'tr': ['bilim', 'fizik', 'kimya', 'biyoloji', 'uzay', 'astronomi', 'evren', 'gezegen', 'mars', 'ay', 'dünya', 'çevre', 'iklim', 'matematik', 'algoritma'],
        'id': ['sains', 'fisika', 'kimia', 'biologi', 'angkasa', 'astronomi', 'alam semesta', 'planet', 'mars', 'bulan', 'bumi', 'lingkungan', 'iklim', 'matematika', 'algoritma'],
        'sv': ['vetenskap', 'fysik', 'kemi', 'biologi', 'rymd', 'astronomi', 'universum', 'planet', 'mars', 'måne', 'jord', 'miljö', 'klimat', 'matematik', 'algoritm'],
        'ko': ['과학', '물리', '화학', '생물', '우주', '천문', '행성', '화성', '달', '지구', '환경', '기후', '수학', '알고리즘'],
        'vi': ['khoahoc', 'vatly', 'hoahoc', 'sinhhoc', 'vutru', 'thienvan', 'hanhtinh', 'saoha', 'mattrang', 'traidat', 'moitruong', 'khihau', 'toanhoc', 'thuattoan'],
        'uk': ['наука', 'фізика', 'хімія', 'біологія', 'космос', 'астрономія', 'всесвіт', 'планета', 'марс', 'місяць', 'земля', 'довкілля', 'клімат', 'математика', 'алгоритм'],
        'fa': ['علم', 'فیزیک', 'شیمی', 'زیست‌شناسی', 'فضا', 'نجوم', 'جهان', 'سیاره', 'مریخ', 'ماه', 'زمین', 'محیط زیست', 'آب و هوا', 'ریاضیات', 'الگوریتم']
    },
    'health': {
        'en': ['health', 'medicine', 'doctor', 'hospital', 'virus', 'covid', 'cancer', 'disease', 'vaccine', 'mental health', 'fitness', 'diet', 'drug', 'pharmacy', 'surgery'],
        'fr': ['santé', 'médecine', 'médecin', 'hôpital', 'virus', 'covid', 'cancer', 'maladie', 'vaccin', 'santé mentale', 'forme', 'régime', 'médicament', 'pharmacie', 'chirurgie'],
        'ar': ['صحة', 'طب', 'طبيب', 'مستشفى', 'فيروس', 'كورونا', 'سرطان', 'مرض', 'لقاح', 'صحة نفسية', 'لياقة', 'حمية', 'دواء', 'صيدلية', 'جراحة'],
        'es': ['salud', 'medicina', 'médico', 'hospital', 'virus', 'covid', 'cáncer', 'enfermedad', 'vacuna', 'salud mental', 'fitness', 'dieta', 'fármaco', 'farmacia', 'cirugía'],
        'de': ['gesundheit', 'medizin', 'arzt', 'krankenhaus', 'virus', 'covid', 'krebs', 'krankheit', 'impfung', 'psychische gesundheit', 'fitness', 'diät', 'medikament', 'apotheke', 'chirurgie'],
        'it': ['salute', 'medicina', 'dottore', 'ospedale', 'virus', 'covid', 'cancro', 'malattia', 'vaccino', 'salute mentale', 'fitness', 'dieta', 'farmaco', 'farmacia', 'chirurgia'],
        'ru': ['здоровье', 'медицина', 'врач', 'больница', 'вирус', 'ковид', 'рак', 'болезнь', 'вакцина', 'психическое здоровье', 'фитнес', 'диета', 'лекарство', 'аптека', 'хирургия'],
        'zh': ['健康', '医学', '医生', '医院', '病毒', '新冠', '癌症', '疾病', '疫苗', '心理健康', '健身', '饮食', '药物', '药房', '手术'],
        'pt': ['saúde', 'medicina', 'médico', 'hospital', 'vírus', 'covid', 'câncer', 'doença', 'vacina', 'saúde mental', 'fitness', 'dieta', 'droga', 'farmácia', 'cirurgia'],
        'ja': ['健康', '医学', '医師', '病院', 'ウイルス', 'コロナ', 'がん', '病気', 'ワクチン', 'メンタルヘルス', 'フィットネス', 'ダイエット', '薬', '薬局', '手術'],
        'nl': ['gezondheid', 'geneeskunde', 'arts', 'ziekenhuis', 'virus', 'covid', 'kanker', 'ziekte', 'vaccin', 'geestelijke gezondheid', 'fitness', 'dieet', 'medicijn', 'apotheek', 'chirurgie'],
        'pl': ['zdrowie', 'medycyna', 'lekarz', 'szpital', 'wirus', 'covid', 'rak', 'choroba', 'szczepionka', 'zdrowie psychiczne', 'fitness', 'dieta', 'lek', 'apteka', 'chirurgia'],
        'tr': ['sağlık', 'tıp', 'doktor', 'hastane', 'virüs', 'kovid', 'kanser', 'hastalık', 'aşı', 'akıl sağlığı', 'fitness', 'diyet', 'ilaç', 'eczane', 'cerrahi'],
        'id': ['kesehatan', 'kedokteran', 'dokter', 'rumah sakit', 'virus', 'covid', 'kanker', 'penyakit', 'vaksin', 'kesehatan mental', 'kebugaran', 'diet', 'obat', 'apotek', 'bedah'],
        'sv': ['hälsa', 'medicin', 'läkare', 'sjukhus', 'virus', 'covid', 'cancer', 'sjukdom', 'vaccin', 'psykisk hälsa', 'fitness', 'diet', 'läkemedel', 'apotek', 'kirurgi'],
        'ko': ['건강', '의학', '의사', '병원', '바이러스', '코로나', '암', '질병', '백신', '정신 건강', '피트니스', '다이어트', '약', '약국', '수술'],
        'vi': ['suckhoe', 'yhoc', 'bacsi', 'benhvien', 'virus', 'covid', 'ungthu', 'benh', 'vaccine', 'suckhoetamthan', 'thehinh', 'an kieng', 'thuoc', 'nhathuoc', 'phauthuat'],
        'uk': ['здоров\'я', 'медицина', 'лікар', 'лікаря', 'вірус', 'ковід', 'рак', 'хвороба', 'вакцина', 'психічне здоров\'я', 'фітнес', 'дієта', 'ліки', 'аптека', 'хірургія'],
        'fa': ['سلامت', 'پزشکی', 'دکتر', 'بیمارستان', 'ویروس', 'کرونا', 'سرطان', 'بیماری', 'واکسن', 'سلامت روان', 'تناسب اندام', 'رژیم', 'دارو', 'داروخانه', 'جراحی']
    },
    
    # ===================
    # GEOGRAPHY
    # ===================
    'geography': {
        'en': ['city', 'country', 'river', 'mountain', 'island', 'ocean', 'capital', 'province', 'state', 'region', 'north', 'south', 'east', 'west', 'village', 'lake', 'park', 'census'],
        'fr': ['ville', 'pays', 'rivière', 'fleuve', 'montagne', 'île', 'océan', 'capitale', 'province', 'état', 'région', 'nord', 'sud', 'est', 'ouest', 'village', 'lac', 'parc', 'recensement'],
        'ar': ['مدينة', 'دولة', 'نهر', 'جبل', 'جزيرة', 'محيط', 'عاصمة', 'مقاطعة', 'ولاية', 'منطقة', 'شمال', 'جنوب', 'شرق', 'غرب', 'قرية', 'بحيرة', 'حديقة', 'تعداد'],
        'es': ['ciudad', 'país', 'río', 'montaña', 'isla', 'océano', 'capital', 'provincia', 'estado', 'región', 'norte', 'sur', 'este', 'oeste', 'pueblo', 'lago', 'parque', 'censo'],
        'de': ['stadt', 'land', 'fluss', 'berg', 'insel', 'ozean', 'hauptstadt', 'provinz', 'staat', 'region', 'norden', 'süden', 'osten', 'westen', 'dorf', 'see', 'park', 'volkszählung'],
        'it': ['città', 'paese', 'fiume', 'montagna', 'isola', 'oceano', 'capitale', 'provincia', 'stato', 'regione', 'nord', 'sud', 'est', 'ovest', 'villaggio', 'lago', 'parco', 'censimento'],
        'ru': ['город', 'страна', 'река', 'гора', 'остров', 'океан', 'столица', 'провинция', 'штат', 'регион', 'север', 'юг', 'восток', 'запад', 'деревня', 'озеро', 'парк', 'перепись'],
        'zh': ['城市', '国家', '河流', '山脉', '岛屿', '海洋', '首都', '省', '州', '地区', '北', '南', '东', '西', '村', '湖', '公园', '人口普查'],
        'pt': ['cidade', 'país', 'rio', 'montanha', 'ilha', 'oceano', 'capital', 'província', 'estado', 'região', 'norte', 'sul', 'leste', 'oeste', 'vila', 'lago', 'parque', 'censo'],
        'ja': ['都市', '国', '川', '山', '島', '海', '首都', '県', '州', '地域', '北', '南', '東', '西', '村', '湖', '公園', '国勢調査'],
        'nl': ['stad', 'land', 'rivier', 'berg', 'eiland', 'oceaan', 'hoofdstad', 'provincie', 'staat', 'regio', 'noord', 'zuid', 'oost', 'west', 'dorp', 'meer', 'park', 'telling'],
        'pl': ['miasto', 'kraj', 'rzeka', 'góra', 'wyspa', 'ocean', 'stolica', 'prowincja', 'stan', 'region', 'północ', 'południe', 'wschód', 'zachód', 'wieś', 'jezioro', 'park', 'spis'],
        'tr': ['şehir', 'ülke', 'nehir', 'dağ', 'ada', 'okyanus', 'başkent', 'il', 'eyalet', 'bölge', 'kuzey', 'güney', 'doğu', 'batı', 'köy', 'göl', 'park', 'sayım'],
        'id': ['kota', 'negara', 'sungai', 'gunung', 'pulau', 'samudra', 'ibu kota', 'provinsi', 'negara bagian', 'wilayah', 'utara', 'selatan', 'timur', 'barat', 'desa', 'danau', 'taman', 'sensus'],
        'sv': ['stad', 'land', 'flod', 'berg', 'ö', 'hav', 'huvudstad', 'provins', 'stat', 'region', 'norr', 'söder', 'öster', 'väster', 'by', 'sjö', 'park', 'folkräkning'],
        'ko': ['도시', '국가', '강', '산', '섬', '바다', '수도', '지방', '주', '지역', '북', '남', '동', '서', '마을', '호수', '공원', '인구 조사'],
        'vi': ['thanhpho', 'quocgia', 'song', 'nui', 'dao', 'daiduong', 'thudo', 'tinh', 'bang', 'khuvuc', 'bac', 'nam', 'dong', 'tay', 'lang', 'ho', 'congvien', 'dieutra'],
        'uk': ['місто', 'країна', 'річка', 'гора', 'острів', 'океан', 'столиця', 'провінція', 'штат', 'регіон', 'північ', 'південь', 'схід', 'захід', 'село', 'озеро', 'парк', 'перепис'],
        'fa': ['شهر', 'کشور', 'رود', 'کوه', 'جزیره', 'اقیانوس', 'پایتخت', 'استان', 'ایالت', 'منطقه', 'شمال', 'جنوب', 'شرق', 'غرب', 'روستا', 'دریاچه', 'پارک', 'سرشماری'],
        'he': ['עיר', 'מדינה', 'נהר', 'הר', 'אי', 'אוקיינוס', 'בירה', 'מחוז', 'צפון', 'דרום', 'מזרח', 'מערב', 'כפר', 'אגם', 'פארק'],
        'ur': ['شہر', 'ملک', 'دریا', 'پہاڑ', 'جزیرہ', 'سمندر', 'دارالحکومت', 'صوبہ', 'ریاست', 'علاقہ', 'شمال', 'جنوب', 'مشرق', 'مغرب', 'گااؤں', 'جھیل', 'پارک'],
        'en': ['city', 'country', 'river', 'mountain', 'island', 'ocean', 'capital', 'province', 'state', 'region', 'north', 'south', 'east', 'west', 'village', 'lake', 'park', 'census', 'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado', 'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho', 'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana', 'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota', 'mississippi', 'missouri', 'montana', 'nebraska', 'nevada', 'hampshire', 'jersey', 'mexico', 'york', 'carolina', 'dakota', 'ohio', 'oklahoma', 'oregon', 'pennsylvania', 'rhode', 'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington', 'wisconsin', 'wyoming', 'district', 'county', 'crater', 'krater', 'canton', 'kanton'],
    },
    'meta': {
        'en': ['wikipedia', 'template', 'category', 'portal', 'user', 'talk', 'file', 'image', 'draft', 'help', 'special', 'bot', 'maintenance', 'fix', 'typo', 'update', 'correction', 'cleanup', 'reference', 'source', 'przypisy', 'kaynak', 'rescuing', 'replacing', 'adding', 'tagging', 'link', 'wikilink'],
    },
    'sport_football': {
        'en': ['football', 'soccer', 'fifa', 'uefa', 'premier league', 'la liga', 'champions league', 'world cup', 'messi', 'ronaldo', 'mbappé', 'fc barcelona', 'real madrid', 'manchester', 'liverpool', 'arsenal', 'chelsea', 'bayern', 'psg', 'juventus', 'goal', 'penalty', 'striker', 'goalkeeper', 'midfielder', 'defender', 'referee', 'fc', 'club', 'united'],
    },

    # ===================
    # BUSINESS & ECONOMY
    # ===================

    'business': {
        'en': ['business', 'economy', 'finance', 'market', 'stock', 'bank', 'invest', 'inflation', 'tax', 'currency', 'euro', 'dollar', 'trade', 'company', 'ceo', 'startup', 'crypto', 'bitcoin', 'blockchain'],
        'fr': ['affaires', 'économie', 'finance', 'marché', 'bourse', 'banque', 'investissement', 'inflation', 'impôt', 'monnaie', 'euro', 'dollar', 'commerce', 'entreprise', 'pdg', 'startup', 'crypto', 'bitcoin'],
        'ar': ['أعمال', 'اقتصاد', 'تمويل', 'سوق', 'أسهم', 'بنك', 'استثمار', 'تضخم', 'ضريبة', 'عملة', 'يورو', 'دولار', 'تجارة', 'شركة', 'مدير', 'عملة مشفرة', 'بيتكوين'],
        'es': ['negocios', 'economía', 'finanzas', 'mercado', 'bolsa', 'banco', 'inversión', 'inflación', 'impuesto', 'moneda', 'euro', 'dólar', 'comercio', 'empresa', 'director', 'startup', 'cripto', 'bitcoin'],
        'de': ['wirtschaft', 'finanzen', 'markt', 'börse', 'bank', 'investition', 'inflation', 'steuer', 'währung', 'euro', 'dollar', 'handel', 'unternehmen', 'chef', 'startup', 'krypto', 'bitcoin'],
        'it': ['affari', 'economia', 'finanza', 'mercato', 'borsa', 'banca', 'investimento', 'inflazione', 'tassa', 'valuta', 'euro', 'dollaro', 'commercio', 'azienda', 'amministratore', 'startup', 'cripto', 'bitcoin'],
        'ru': ['бизнес', 'экономика', 'финансы', 'рынок', 'акции', 'банк', 'инвестиции', 'инфляция', 'налог', 'валюта', 'евро', 'доллар', 'торговля', 'компания', 'директор', 'стартап', 'криптовалюта', 'биткоин'],
        'zh': ['商业', '经济', '金融', '市场', '股票', '银行', '投资', '通货膨胀', '税收', '货币', '欧元', '美元', '贸易', '公司', 'CEO', '创业', '加密货币', '比特币'],
        'pt': ['negócios', 'economia', 'finanças', 'mercado', 'ações', 'banco', 'investimento', 'inflação', 'imposto', 'moeda', 'euro', 'dólar', 'comércio', 'empresa', 'ceo', 'startup', 'cripto', 'bitcoin'],
        'ja': ['ビジネス', '経済', '金融', '市場', '株', '銀行', '投資', 'インフレ', '税金', '通貨', 'ユーロ', 'ドル', '貿易', '会社', '社長', 'スタートアップ', '暗号資産', 'ビットコイン'],
        'nl': ['zaken', 'economie', 'financiën', 'markt', 'aandelen', 'bank', 'investering', 'inflatie', 'belasting', 'valuta', 'euro', 'dollar', 'handel', 'bedrijf', 'ceo', 'startup', 'crypto', 'bitcoin'],
        'pl': ['biznes', 'gospodarka', 'finanse', 'rynek', 'giełda', 'bank', 'inwestycja', 'inflacja', 'podatek', 'waluta', 'euro', 'dolar', 'handel', 'firma', 'ceo', 'startup', 'krypto', 'bitcoin'],
        'tr': ['iş', 'ekonomi', 'finans', 'piyasa', 'hisse', 'banka', 'yatırım', 'enflasyon', 'vergi', 'para birimi', 'euro', 'dolar', 'ticaret', 'şirket', 'ceo', 'girişim', 'kripto', 'bitcoin'],
        'id': ['bisnis', 'ekonomi', 'keuangan', 'pasar', 'saham', 'bank', 'investasi', 'inflasi', 'pajak', 'mata uang', 'euro', 'dolar', 'perdagangan', 'perusahaan', 'ceo', 'startup', 'kripto', 'bitcoin'],
        'sv': ['affärer', 'ekonomi', 'finans', 'marknad', 'aktier', 'bank', 'investering', 'inflation', 'skatt', 'valuta', 'euro', 'dollar', 'handel', 'företag', 'vd', 'startup', 'krypto', 'bitcoin'],
        'ko': ['비즈니스', '경제', '금융', '시장', '주식', '은행', '투자', '인플레이션', '세금', '통화', '유로', '달러', '무역', '회사', '대표', '스타트업', '암호화폐', '비트코인'],
        'vi': ['kinhdoanh', 'kinhte', 'taichinh', 'thitruong', 'chungkhoan', 'nganhang', 'dautu', 'lamphat', 'thue', 'tiente', 'euro', 'dollar', 'thuongmai', 'congty', 'giamdoc', 'khoinghiep', 'crypto', 'bitcoin'],
        'uk': ['бізнес', 'економіка', 'фінанси', 'ринок', 'акції', 'банк', 'інвестиції', 'інфляція', 'податок', 'валюта', 'євро', 'долар', 'торгівля', 'компанія', 'директор', 'стартап', 'криптовалюта', 'біткоїн'],
        'fa': ['کسب و کار', 'اقتصاد', 'مالی', 'بازار', 'بورس', 'بانک', 'سرمایه‌گذاری', 'تورم', 'مالیات', 'ارز', 'یورو', 'دلار', 'تجارت', 'شرکت', 'مدیر عامل', 'استارتاپ', 'رمز ارز', 'بیت کوین']
    },
    
    # ===================
    # TECHNOLOGY
    # ===================
    'tech_general': {
        'en': ['technology', 'software', 'hardware', 'computer', 'smartphone', 'internet', 'web', 'app', 'code', 'python', 'java', 'linux', 'windows', 'apple', 'google', 'microsoft', 'amazon', 'facebook', 'robot', 'ai', 'artificial intelligence'],
        'fr': ['technologie', 'logiciel', 'matériel', 'ordinateur', 'smartphone', 'internet', 'web', 'app', 'code', 'python', 'linux', 'windows', 'robot', 'ia', 'intelligence artificielle'],
        'ar': ['تكنولوجيا', 'برمجيات', 'أجهزة', 'حاسوب', 'هاتف ذكي', 'إنترنت', 'ويب', 'تطبيق', 'كود', 'روبوت', 'ذكاء اصطناعي'],
        'es': ['tecnología', 'software', 'hardware', 'ordenador', 'móvil', 'internet', 'web', 'aplicación', 'código', 'robot', 'ia', 'inteligencia artificial'],
        'de': ['technologie', 'software', 'hardware', 'computer', 'smartphone', 'internet', 'web', 'app', 'code', 'roboter', 'ki', 'künstliche intelligenz'],
        'it': ['tecnologia', 'software', 'hardware', 'computer', 'smartphone', 'internet', 'web', 'app', 'codice', 'robot', 'ia', 'intelligenza artificiale'],
        'ru': ['технология', 'софт', 'железо', 'компьютер', 'смартфон', 'интернет', 'веб', 'приложение', 'код', 'робот', 'ии', 'искусственный интеллект'],
        'zh': ['技术', '软件', '硬件', '计算机', '电脑', '智能手机', '互联网', '网络', '应用', '代码', '机器人', 'AI', '人工智能'],
        'pt': ['tecnologia', 'software', 'hardware', 'computador', 'smartphone', 'internet', 'web', 'app', 'código', 'robô', 'ia', 'inteligência artificial'],
        'ja': ['技術', 'ソフトウェア', 'ハードウェア', 'コンピュータ', 'スマホ', 'インターネット', 'ウェブ', 'アプリ', 'コード', 'ロボット', 'AI', '人工知能'],
        'nl': ['technologie', 'software', 'hardware', 'computer', 'smartphone', 'internet', 'web', 'app', 'code', 'robot', 'ai', 'kunstmatige intelligentie'],
        'pl': ['technologia', 'oprogramowanie', 'sprzęt', 'komputer', 'smartfon', 'internet', 'sieć', 'aplikacja', 'kod', 'robot', 'si', 'sztuczna inteligencja'],
        'tr': ['teknoloji', 'yazılım', 'donanım', 'bilgisayar', 'akıllı telefon', 'internet', 'web', 'uygulama', 'kod', 'robot', 'yapay zeka'],
        'id': ['teknologi', 'perangkat lunak', 'perangkat keras', 'komputer', 'ponsel cerdas', 'internet', 'web', 'aplikasi', 'kode', 'robot', 'ai', 'kecerdasan buatan'],
        'sv': ['teknik', 'mjukvara', 'hårdvara', 'dator', 'smartphone', 'internet', 'webb', 'app', 'kod', 'robot', 'ai', 'artificiell intelligens'],
        'ko': ['기술', '소프트웨어', '하드웨어', '컴퓨터', '스마트폰', '인터넷', '웹', '앱', '코드', '로봇', '인공지능'],
        'vi': ['congnghe', 'phanmem', 'phancung', 'maytinh', 'dienthoai', 'internet', 'web', 'app', 'code', 'robot', 'trituenhtao'],
        'uk': ['технологія', 'програмне забезпечення', 'апаратне забезпечення', 'комп\'ютер', 'смартфон', 'інтернет', 'веб', 'додаток', 'код', 'робот', 'штучний інтелект'],
        'fa': ['تکنولوژی', 'نرم‌افزار', 'سخت‌افزار', 'کامپیوتر', 'گوشی هوشمند', 'اینترنت', 'وب', 'اپلیکیشن', 'کد', 'ربات', 'هوش مصنوعی']
    },

    # ===================
    # ENTERTAINMENT
    # ===================
    'entertainment': {
        'en': ['movie', 'film', 'cinema', 'music', 'song', 'album', 'band', 'concert', 'tv', 'series', 'netflix', 'game', 'gaming', 'video game', 'celebrity', 'festival', 'theater', 'show', 'anime', 'manga', 'cartoon', 'comics'],
        'fr': ['film', 'cinéma', 'musique', 'chanson', 'album', 'groupe', 'concert', 'télévision', 'série', 'jeu vidéo', 'célébrité', 'festival', 'théâtre', 'spectacle', 'animé', 'manga', 'bande dessinée'],
        'ar': ['فيلم', 'سينما', 'موسيقى', 'أغنية', 'ألبوم', 'فرقة', 'حفلة', 'تلفزيون', 'مسلسل', 'لعبة فيديو', 'مشاهير', 'مهرجان', 'مسرح', 'عرض'],
        'es': ['película', 'cine', 'música', 'canción', 'álbum', 'grupo', 'concierto', 'televisión', 'serie', 'videojuego', 'famoso', 'festival', 'teatro', 'espectáculo'],
        'de': ['film', 'kino', 'musik', 'lied', 'album', 'band', 'konzert', 'fernsehen', 'serie', 'videospiel', 'promi', 'festival', 'theater', 'show'],
        'it': ['film', 'cinema', 'musica', 'canzone', 'album', 'gruppo', 'concerto', 'televisione', 'serie', 'videogioco', 'celebrità', 'festival', 'teatro', 'spettacolo'],
        'ru': ['фильм', 'кино', 'музыка', 'песня', 'альбом', 'группа', 'концерт', 'телевидение', 'сериал', 'видеоигра', 'знаменитость', 'фестиваль', 'театр', 'шоу'],
        'zh': ['电影', '影片', '影院', '音乐', '歌曲', '专辑', '乐队', '演唱会', '电视', '剧集', '游戏', '电子游戏', '明星', '节日', '剧院', '演出'],
        'pt': ['filme', 'cinema', 'música', 'canção', 'álbum', 'banda', 'show', 'tv', 'série', 'jogo', 'videogame', 'famoso', 'festival', 'teatro', 'espetáculo'],
        'ja': ['映画', 'シネマ', '音楽', '歌', 'アルバム', 'バンド', 'コンサート', 'テレビ', 'ドラマ', 'ゲーム', '有名人', '祭り', '劇場', 'ショー'],
        'nl': ['film', 'bioscoop', 'muziek', 'lied', 'album', 'band', 'concert', 'tv', 'serie', 'spel', 'videogame', 'beroemdheid', 'festival', 'theater', 'show'],
        'pl': ['film', 'kino', 'muzyka', 'piosenka', 'album', 'zespół', 'koncert', 'tv', 'serial', 'gra', 'celebryta', 'festiwal', 'teatr', 'przedstawienie'],
        'tr': ['film', 'sinema', 'müzik', 'şarkı', 'albüm', 'grup', 'konser', 'tv', 'dizi', 'oyun', 'video oyunu', 'ünlü', 'festival', 'tiyatro', 'gösteri'],
        'id': ['film', 'bioskop', 'musik', 'lagu', 'album', 'band', 'konser', 'tv', 'seri', 'permainan', 'video game', 'selebriti', 'festival', 'teater', 'pertunjukan'],
        'sv': ['film', 'biograf', 'musik', 'låt', 'album', 'band', 'konsert', 'tv', 'serie', 'spel', 'tv-spel', 'kändis', 'festival', 'teater', 'show'],
        'ko': ['영화', '극장', '음악', '노래', '앨범', '밴드', '콘서트', 'TV', '드라마', '게임', '연예인', '축제', '극장', '쇼'],
        'vi': ['phim', 'rapchieuphim', 'amnhac', 'baihat', 'album', 'nhomnhac', 'buoibieudien', 'tv', 'phimtruyenhinh', 'game', 'trochoi', 'nguoinoitieng', 'lehoi', 'nhahat', 'show'],
        'uk': ['фільм', 'кіно', 'музика', 'пісня', 'альбом', 'гурт', 'концерт', 'тб', 'серіал', 'гра', 'відеогра', 'знаменитість', 'фестиваль', 'театр', 'шоу'],
        'fa': ['فیلم', 'سینما', 'موسیقی', 'آهنگ', 'آلبوم', 'گروه', 'کنسرت', 'تلویزیون', 'سریال', 'بازی', 'بازی ویدیویی', 'سلبریتی', 'جشنواره', 'تئاتر', 'نمایش']
    },

    # ===================
    # CULTURE & EDUCATION
    # ===================
    'culture': {
        'en': ['art', 'history', 'religion', 'literature', 'museum', 'book', 'painting', 'tradition', 'university', 'school', 'student', 'research', 'professor', 'education', 'philosophy', 'language', 'church', 'mosque', 'temple', 'cathedral', 'chapel'],
        'fr': ['art', 'histoire', 'religion', 'littérature', 'musée', 'livre', 'peinture', 'tradition', 'université', 'école', 'étudiant', 'recherche', 'professeur', 'éducation', 'philosophie', 'langue', 'église', 'mosquée', 'temple', 'cathédrale', 'chapelle'],
        'ar': ['فن', 'تاريخ', 'دين', 'أدب', 'متحف', 'كتاب', 'رسم', 'تقليد', 'جامعة', 'مدرسة', 'طالب', 'بحث', 'أستاذ', 'تعليم', 'فلسفة', 'لغة'],
        'es': ['arte', 'historia', 'religión', 'literatura', 'museo', 'libro', 'pintura', 'tradición', 'universidad', 'escuela', 'estudiante', 'investigación', 'profesor', 'educación', 'filosofía', 'idioma'],
        'de': ['kunst', 'geschichte', 'religion', 'literatur', 'museum', 'buch', 'malerei', 'tradition', 'universität', 'schule', 'student', 'forschung', 'professor', 'bildung', 'philosophie', 'sprache'],
        'it': ['arte', 'storia', 'religione', 'letteratura', 'museo', 'libro', 'pittura', 'tradizione', 'università', 'scuola', 'studente', 'ricerca', 'professore', 'istruzione', 'filosofia', 'lingua'],
        'ru': ['искусство', 'история', 'религия', 'литература', 'музей', 'книга', 'живопись', 'традиция', 'университет', 'школа', 'студент', 'исследование', 'профессор', 'образование', 'философия', 'язык'],
        'zh': ['艺术', '历史', '宗教', '文学', '博物馆', '书籍', '绘画', '传统', '大学', '学校', '学生', '研究', '教授', '教育', '哲学', '语言'],
        'pt': ['arte', 'história', 'religião', 'literatura', 'museu', 'livro', 'pintura', 'tradição', 'universidade', 'escola', 'estudante', 'pesquisa', 'professor', 'educação', 'filosofia', 'língua'],
        'ja': ['芸術', '歴史', '宗教', '文学', '博物館', '本', '絵画', '伝統', '大学', '学校', '学生', '研究', '教授', '教育', '哲学', '言語'],
        'nl': ['kunst', 'geschiedenis', 'religie', 'literatuur', 'museum', 'boek', 'schilderij', 'traditie', 'universiteit', 'school', 'student', 'onderzoek', 'professor', 'onderwijs', 'filosofie', 'taal'],
        'pl': ['sztuka', 'historia', 'religia', 'literatura', 'muzeum', 'książka', 'malarstwo', 'tradycja', 'uniwersytet', 'szkoła', 'student', 'badania', 'profesor', 'edukacja', 'filozofia', 'język'],
        'tr': ['sanat', 'tarih', 'din', 'edebiyat', 'müze', 'kitap', 'resim', 'gelenek', 'üniversite', 'okul', 'öğrenci', 'araştırma', 'profesör', 'eğitim', 'felsefe', 'dil'],
        'id': ['seni', 'sejarah', 'agama', 'sastra', 'museum', 'buku', 'lukisan', 'tradisi', 'universitas', 'sekolah', 'mahasiswa', 'penelitian', 'profesor', 'pendidikan', 'filsafat', 'bahasa'],
        'sv': ['konst', 'historia', 'religion', 'litteratur', 'museum', 'bok', 'målning', 'tradition', 'universitet', 'skola', 'student', 'forskning', 'professor', 'utbildning', 'filosofi', 'språk'],
        'ko': ['예술', '역사', '종교', '문학', '박물관', '책', '회화', '전통', '대학교', '학교', '학생', '연구', '교수', '교육', '철학', '언어'],
        'vi': ['nghethuat', 'lichsu', 'tongiao', 'vanhoc', 'baotang', 'sach', 'hoihqa', 'truyenthong', 'daihoc', 'truonghoc', 'sinhvien', 'nghiencuu', 'giaosu', 'giaoduc', 'triethoc', 'ngonngu'],
        'uk': ['мистецтво', 'історія', 'релігія', 'література', 'музей', 'книга', 'живопис', 'традиція', 'університет', 'школа', 'студент', 'дослідження', 'професор', 'освіта', 'філософія', 'мова'],
        'fa': ['هنر', 'تاریخ', 'مذهب', 'ادبیات', 'موزه', 'کتاب', 'نقاشی', 'سنت', 'دانشگاه', 'مدرسه', 'دانشجو', 'تحقیق', 'استاد', 'آموزش', 'فلسفه', 'زبان']
    },
    'transport': {
        'en': ['transport', 'traffic', 'road', 'highway', 'route', 'train', 'bus', 'metro', 'airport', 'flight', 'airline', 'car', 'vehicle', 'truck', 'driver', 'bridge', 'tunnel', 'station'],
        'fr': ['transport', 'trafic', 'route', 'autoroute', 'train', 'bus', 'métro', 'aéroport', 'vol', 'compagnie aérienne', 'voiture', 'véhicule', 'camion', 'chauffeur', 'pont', 'tunnel', 'gare'],
        'ar': ['نقل', 'حركة المرور', 'طريق', 'طريق سريع', 'قطار', 'حافلة', 'مترو', 'مطار', 'رحلة طيران', 'شركة طيران', 'سيارة', 'مركبة', 'شاحنة', 'سائق', 'جسر', 'نفق', 'محطة'],
        'es': ['transporte', 'tráfico', 'carretera', 'autopista', 'ruta', 'tren', 'autobús', 'metro', 'aeropuerto', 'vuelo', 'aerolínea', 'coche', 'vehículo', 'camión', 'conductor', 'puente', 'túnel', 'estación'],
        'de': ['verkehr', 'straße', 'autobahn', 'route', 'zug', 'bus', 'u-bahn', 'flughafen', 'flug', 'fluggesellschaft', 'auto', 'fahrzeug', 'lkw', 'fahrer', 'brücke', 'tunnel', 'bahnhof'],
        'it': ['traffico', 'strada', 'autostrada', 'percorso', 'treno', 'autobus', 'metro', 'aeroporto', 'volo', 'compagnia aerea', 'auto', 'veicolo', 'camion', 'autista', 'ponte', 'galleria', 'stazione'],
        'ru': ['транспорт', 'трафик', 'дорога', 'шоссе', 'маршрут', 'поезд', 'автобус', 'метро', 'аэропорт', 'рейс', 'авиакомпания', 'автомобиль', 'машина', 'грузовик', 'водитель', 'мост', 'туннель', 'станция'],
        'zh': ['交通', '道路', '公路', '路线', '火车', '巴士', '地铁', '机场', '航班', '航空公司', '汽车', '车辆', '卡车', '司机', '桥梁', '隧道', '车站'],
        'pt': ['transporte', 'tráfego', 'estrada', 'rodovia', 'rota', 'trem', 'ônibus', 'metrô', 'aeroporto', 'voo', 'companhia aérea', 'carro', 'veículo', 'caminhão', 'motorista', 'ponte', 'túnel', 'estação'],
        'ja': ['交通', '道路', '高速道路', 'ルート', '電車', 'バス', '地下鉄', '空港', 'フライト', '航空会社', '車', '車両', 'トラック', '運転手', '橋', 'トンネル', '駅'],
        'nl': ['transport', 'verkeer', 'weg', 'snelweg', 'route', 'trein', 'bus', 'metro', 'luchthaven', 'vlucht', 'luchtvaartmaatschappij', 'auto', 'voertuig', 'vrachtwagen', 'chauffeur', 'brug', 'tunnel', 'station'],
        'pl': ['transport', 'ruch', 'droga', 'autostrada', 'trasa', 'pociąg', 'autobus', 'metro', 'lotnisko', 'lot', 'linia lotnicza', 'samochód', 'pojazd', 'ciężarówka', 'kierowca', 'most', 'tunel', 'stacja'],
        'tr': ['ulaşım', 'trafik', 'yol', 'otoyol', 'rota', 'tren', 'otobüs', 'metro', 'havalimanı', 'uçuş', 'havayolu', 'araba', 'araç', 'kamyon', 'sürücü', 'köprü', 'tünel', 'istasyon'],
        'id': ['transportasi', 'lalu lintas', 'jalan', 'jalan raya', 'rute', 'kereta', 'bus', 'metro', 'bandara', 'penerbangan', 'maskapai', 'mobil', 'kendaraan', 'truk', 'sopir', 'jembatan', 'terowongan', 'stasiun'],
        'sv': ['transport', 'trafik', 'väg', 'motorväg', 'rutt', 'tåg', 'buss', 'tunnelbana', 'flygplats', 'flyg', 'flygbolag', 'bil', 'fordon', 'lastbil', 'förare', 'bro', 'tunnel', 'station'],
        'ko': ['교통', '도로', '고속도로', '경로', '기차', '버스', '지하철', '공항', '비행', '항공사', '자동차', '차량', '트럭', '운전사', '다리', '터널', '역'],
        'vi': ['giaothong', 'duong', 'caotoc', 'lotrinh', 'tauhoa', 'xebuyt', 'taudienngam', 'sanbay', 'chuyenbay', 'hanghangkhong', 'xehoi', 'phuongtien', 'xetai', 'taixe', 'cau', 'ham', 'nhaga'],
        'uk': ['транспорт', 'трафік', 'дорога', 'шосе', 'маршрут', 'поїзд', 'автобус', 'метро', 'аеропорт', 'рейс', 'авіакомпанія', 'автомобіль', 'машина', 'вантажівка', 'водій', 'міст', 'тунель', 'станція'],
        'fa': ['حمل و نقل', 'ترافیک', 'جاده', 'بزرگراه', 'مسیر', 'قطار', 'اتوبوس', 'مترو', 'فرودگاه', 'پرواز', 'شرکت هواپیمایی', 'ماشین', 'وسیله نقلیه', 'کامیون', 'راننده', 'پل', 'تونل', 'ایستگاه']
    }
}

# Extensive list of meta-prefixes for all supported languages
META_PREFIXES = {
    # English
    'user', 'file', 'talk', 'template', 'category', 'wikipedia', 'page', 'module', 'media', 'help', 'special', 'draft',
    # French
    'utilisateur', 'fichier', 'discussion', 'modèle', 'catégorie', 'projet', 'aide', 'spécial', 'brouillon',
    # German
    'benutzer', 'datei', 'diskussion', 'vorlage', 'kategorie', 'hilfe', 'spezial', 'entwurf',
    # Spanish
    'usuario', 'archivo', 'discusión', 'plantilla', 'categoría', 'ayuda', 'especial', 'borrador',
    # Italian
    'utente', 'immagine', 'discussione', 'modello', 'categoria', 'aiuto', 'speciale', 'bozza',
    # Russian
    'пользователь', 'файл', 'обсуждение', 'шаблон', 'категория', 'проект', 'помощь', 'служебная', 'черновик',
    # Chinese
    '用户', '文件', '讨论', '模板', '分类', '维基百科', '帮助', '特殊', '草稿',
    # Arabic
    'مستخدم', 'ملف', 'نقاش', 'قالب', 'تصنيف', 'ويكيبيديا', 'مساعدة', 'خاص', 'مسودة',
    # Portuguese
    'usuário', 'ficheiro', 'discussão', 'predefinição', 'categoria', 'ajuda', 'especial', 'rascunho',
    # Japanese
    '利用者', 'ファイル', 'ノート', 'template', 'category', 'wikipedia', 'help', '特別',
    # Dutch
    'gebruiker', 'bestand', 'overleg', 'sjabloon', 'categorie', 'help', 'speciaal',
    # Polish
    'użytkownik', 'plik', 'dyskusja', 'szablon', 'kategoria', 'pomoc', 'specjalna',
    # Turkish
    'kullanıcı', 'dosya', 'tartışma', 'şablon', 'kategori', 'yardım', 'özel',
    # Indonesian
    'pengguna', 'berkas', 'pembicaraan', 'templat', 'kategori', 'bantuan', 'istimewa',
    # Swedish
    'användare', 'fil', 'diskussion', 'mall', 'kategori', 'hjälp', 'special',
    # Korean
    '사용자', '파일', '토론', '틀', '분류', '위키백과', '도움말', '특수',
    # Vietnamese
    'thanhvien', 'taptin', 'thaoluan', 'banmau', 'theloai', 'trogiup', 'dacbiet',
    # Ukrainian
    'користувач', 'файл', 'обговорення', 'шаблон', 'категорія', 'довідка', 'спеціальна',
    # Persian
    'کاربر', 'پرونده', 'بحث', 'الگو', 'رده', 'ویکی‌پدیا', 'راهنما', 'ویژه',
    # Hebrew
    'משתמש', 'קובץ', 'שיחה', 'תבנית', 'קטגוריה', 'ויקיפדיה', 'עזרה', 'מיוחד', 'טיוטה',
    # Urdu
    'صارف', 'فائل', 'تبادلہ خیال', 'سانچہ', 'زمرہ', 'ویکیپیڈیا', 'معاونت', 'خاص'
}

# ============================================
# SUBTYPE KEYWORDS (Multi-language)
# For detailed analysis within main categories
# ============================================
SUBTYPE_KEYWORDS = {
    'sport': {
        'football': {
            'en': ['football', 'soccer', 'fifa', 'uefa', 'premier league', 'la liga', 'champions league', 'world cup', 'messi', 'ronaldo', 'mbappé', 'haaland', 'bellingham', 'kane', 'salah', 'fc barcelona', 'real madrid', 'manchester city', 'liverpool', 'arsenal', 'bayern munich', 'psg', 'juventus', 'inter milan', 'ac milan', 'goalkeeper', 'penalty', 'offside', 'var', 'striker', 'midfielder', 'defender'],
            'fr': ['football', 'foot', 'ligue 1', 'coupe du monde', 'euro', 'om', 'psg', 'ol', 'monaco', 'but', 'gardien', 'attaquant', 'défenseur', 'milieu', 'carton rouge', 'arbitre'],
            'ar': ['كرة القدم', 'فيفا', 'كأس العالم', 'دوري أبطال', 'ريال مدريد', 'برشلونة', 'مانشستر', 'ليفربول', 'بايرن', 'هدف', 'ركلة جزاء', 'حارس مرمى', 'مهاجم', 'مدافع', 'حكم', 'تسلل'],
            'es': ['fútbol', 'futbol', 'la liga', 'copa del rey', 'mundial', 'gol', 'portero', 'delantero', 'defensa', 'centrocampista', 'penalti', 'fuera de juego', 'árbitro'],
            'de': ['fußball', 'bundesliga', 'dfb', 'wm', 'em', 'tor', 'elfmeter', 'torwart', 'stürmer', 'verteidiger', 'mittelfeld', 'schiedsrichter', 'abseits'],
            'it': ['calcio', 'serie a', 'scudetto', 'coppa italia', 'gol', 'rigore', 'portiere', 'attaccante', 'difensore', 'centrocampista', 'arbitro', 'fuorigioco'],
            'ru': ['футбол', 'чемпионат мира', 'премьер-лига', 'зенит', 'спартак', 'цска', 'гол', 'пенальти', 'вратарь', 'нападающий', 'защитник', 'судья'],
            'zh': ['足球', '世界杯', '欧冠', '英超', '西甲', '意甲', '德甲', '中超', '进球', '点球', '守门员', '前锋', '后卫', '裁判'],
            'pt': ['futebol', 'brasileirão', 'libertadores', 'copa do mundo', 'gol', 'pênalti', 'goleiro', 'atacante', 'zagueiro', 'meio-campo', 'arbitro'],
            'ja': ['サッカー', 'Jリーグ', 'ワールドカップ', 'ゴール', 'PK', 'ゴールキーパー', 'ストライカー', 'ディフェンダー', 'ミッドフィールダー', '審判']
        },
        'basketball': {
            'en': ['basketball', 'nba', 'wnba', 'euroleague', 'fiba', 'lebron', 'curry', 'giannis', 'jokic', 'luka', 'tatum', 'lakers', 'celtics', 'warriors', 'bulls', 'nuggets', 'heat', 'dunk', 'three-pointer', 'playoffs', 'finals'],
            'fr': ['basket', 'nba', 'pro a', 'panier', 'dunk', 'lancer franc', 'meneur', 'ailier', 'pivot'],
            'ar': ['كرة السلة', 'الدوري الاميركي', 'سلة', 'دنك', 'رمية ثلاثية'],
            'es': ['baloncesto', 'nba', 'acb', 'canasta', 'mate', 'triple', 'playoff'],
            'de': ['basketball', 'nba', 'bbl', 'korb', 'dunking', 'dreier'],
            'it': ['pallacanestro', 'basket', 'nba', 'serie a', 'canestro', 'schiacciata', 'tiro da tre'],
            'ru': ['баскетбол', 'нба', 'единая лига', 'корзина', 'данк', 'трехочковый'],
            'zh': ['篮球', 'NBA', 'CBA', '扣篮', '三分球', '季后赛'],
            'pt': ['basquete', 'nba', 'nbb', 'cesta', 'enterrada', 'três pontos'],
            'ja': ['バスケットボール', 'Bリーグ', 'NBA', 'ダンク', 'スリーポイント']
        },
        'tennis': {
            'en': ['tennis', 'wimbledon', 'us open', 'french open', 'roland garros', 'australian open', 'atp', 'wta', 'djokovic', 'nadal', 'alcaraz', 'sinner', 'swiatek', 'sabalenka', 'gauff', 'grand slam', 'ace', 'break point', 'deuce'],
            'fr': ['tennis', 'roland garros', 'ace', 'service', 'jeu décisif', 'terre battue'],
            'ar': ['تنس', 'كرة المضرب', 'ويمبلدون', 'رولان غاروس', 'نادال', 'ديوكوفيتش'],
            'es': ['tenis', 'saque', 'volea', 'tierra batida', 'pista dura'],
            'de': ['tennis', 'aufschlag', 'vorhand', 'rückhand', 'satz'],
            'it': ['tennis', 'servizio', 'dritto', 'rovescio', 'terra rossa'],
            'ru': ['теннис', 'подача', 'эйс', 'тай-брейк', 'ракетка'],
            'zh': ['网球', '澳网', '法网', '温网', '美网', '大满贯'],
            'pt': ['tênis', 'saque', 'ace', 'grand slam'],
            'ja': ['テニス', '全豪', '全佛', 'ウィンブルドン', '全米', 'サーブ']
        },
        'cricket': {
            'en': ['cricket', 'icc', 'ipl', 'world cup', 'test match', 't20', 'odi', 'ashes', 'kohli', 'dhoni', 'rohit', 'babar azam', 'smith', 'wicket', 'century', 'six', 'four', 'bowler', 'batsman'],
            'ar': ['كريكت', 'كريكيت'],
            'fr': ['cricket', 'guichet'],
            'de': ['cricket', 'kriket'],
            'es': ['críquet'],
            'pt': ['críquete'],
            'ja': ['クリケット'],
            'zh': ['板球'],
            'ru': ['крикет'],
            'hi': ['cricket', 'ipl', 'wicket', 'run', 'century'] # Hindi hints often appear in English text
        },
        'rugby': {
            'en': ['rugby', 'six nations', 'world cup', 'all blacks', 'wallabies', 'springboks', 'super rugby', 'try', 'scrum', 'tackle', 'conversion', 'penalty'],
            'fr': ['rugby', 'top 14', 'tournoi des six nations', 'xv de france', 'essai', 'mêlée', 'plaquage', 'transformation'],
            'it': ['rugby', 'meta', 'mischia', 'placcaggio'],
            'es': ['rugby', 'ensayo', 'melé'],
            'de': ['rugby', 'versuch', 'gedränge'],
            'ja': ['ラグビー', 'トライ', 'スクラム'],
            'ar': ['رجبي'],
            'ru': ['регби']
        },
        'f1': {
            'en': ['formula 1', 'f1', 'fia', 'grand prix', 'verstappen', 'hamilton', 'leclerc', 'norris', 'alonso', 'ferrari', 'red bull', 'mercedes', 'mclaren', 'pit stop', 'pole position', 'lap', 'safety car', 'drs'],
            'fr': ['formule 1', 'f1', 'grand prix', 'pole position', 'arrêt au stand', 'pilote'],
            'ar': ['فورمولا 1', 'سباق', 'جائزة كبرى', 'فيراري', 'مرسيدس'],
            'es': ['fórmula 1', 'f1', 'gran premio', 'pole', 'boxes'],
            'de': ['formel 1', 'f1', 'großer preis', 'boxenstopp', 'rennstrecke'],
            'it': ['formula 1', 'f1', 'gran premio', 'ferrari', 'monza', 'imola'],
            'ru': ['формула-1', 'ф1', 'гран-при', 'трасса', 'пилот'],
            'zh': ['F1', '一级方程式', '大奖赛', '维斯塔潘', '汉密尔顿'],
            'pt': ['fórmula 1', 'f1', 'grande prêmio', 'interlagos', 'ayrton senna'],
            'ja': ['F1', 'フォーミュラ1', 'グランプリ', '鈴鹿', 'ホンダ']
        },
        'boxing': {
            'en': ['boxing', 'wbc', 'wba', 'ibf', 'wbo', 'fury', 'usyk', 'joshua', 'canelo', 'knockout', 'ko', 'tko', 'heavyweight', 'ring', 'round', 'jab', 'uppercut'],
            'fr': ['boxe', 'boxeur', 'ko', 'ring', 'poids lourds'],
            'ar': ['ملاكمة', 'حلبة', 'وزن ثقيل', 'ضربة قاضية'],
            'es': ['boxeo', 'boxeador', 'ko', 'ring', 'peso pesado'],
            'ru': ['бокс', 'ринг', 'нокаут', 'раунд'],
            'de': ['boxen', 'boxer', 'ko', 'ring', 'schwergewicht'],
            'ja': ['ボクシング', 'KO', 'リング'],
            'zh': ['拳击', '拳王', 'KO']
        },
        'mma': {
            'en': ['mma', 'ufc', 'bellator', 'pfl', 'octagon', 'mcgregor', 'khabib', 'jon jones', 'islam makhachev', 'adesanya', 'pereira', 'submission', 'choke', 'takedown'],
            'fr': ['mma', 'ufc', 'octogone', 'soumission', 'cage'],
            'ru': ['мма', 'юфс', 'хабиб', 'октагон', 'борьба'],
            'pt': ['mma', 'ufc', 'jiu-jitsu', 'octógono', 'finalização'],
            'es': ['mma', 'ufc', 'octágono', 'sumisión'],
            'ar': ['فنون قتالية مختلطة', 'يو اف سي'],
            'ja': ['総合格闘技', 'RIZIN', 'UFC'],
            'zh': ['综合格斗', 'UFC']
        },
        'athletics': {
            'en': ['athletics', 'track and field', 'olympics', 'world athletics', '100m', 'marathon', 'sprint', 'usain bolt', 'lyles', 'duplantis', 'high jump', 'long jump', 'javelin'],
            'fr': ['athlétisme', 'marathon', 'sprint', 'saut en hauteur', 'perche'],
            'de': ['leichtathletik', 'sprint', 'marathon', 'weitsprung'],
            'ru': ['легкая атлетика', 'марафон', 'спринт', 'прыжки'],
            'es': ['atletismo', 'maratón', 'velocidad', 'salto'],
            'ar': ['ألعاب قوى', 'جري', 'وثب'],
            'ja': ['陸上競技', 'マラソン', '短距離'],
            'zh': ['田径', '马拉松', '短跑']
        },
        'swimming': {
            'en': ['swimming', 'fina', 'world aquatics', 'freestyle', 'butterfly', 'breaststroke', 'backstroke', 'relay', 'phelps', 'ledecky', 'marchand', 'pool'],
            'fr': ['natation', 'nage', 'piscine', 'crawl', 'papillon', 'brasse'],
            'ru': ['плавание', 'бассейн', 'кроль', 'брасс'],
            'es': ['natación', 'piscina', 'libre', 'mariposa'],
            'de': ['schwimmen', 'freistil', 'brustschwimmen'],
            'ja': ['水泳', '競泳', '平泳ぎ'],
            'zh': ['游泳', '自由泳', '蛙泳'],
            'ar': ['سباحة']
        },
        'cycling': {
            'en': ['cycling', 'uci', 'tour de france', 'giro d\'italia', 'vuelta a espana', 'pogacar', 'vingegaard', 'peloton', 'stage win', 'yellow jersey'],
            'fr': ['cyclisme', 'vélo', 'tour de france', 'maillot jaune', 'étape'],
            'es': ['ciclismo', 'vuelta', 'etapa', 'maillot'],
            'it': ['ciclismo', 'giro', 'tappa', 'maglia rosa'],
            'nl': ['wielrennen', 'koers', 'etappe'],
            'de': ['radsport', 'tour', 'etappe'],
            'ja': ['自転車競技', 'ツール・ド・フランス'],
            'zh': ['自行车', '环法']
        },
        'golf': {
            'en': ['golf', 'pga tour', 'liv golf', 'masters', 'tiger woods', 'mcilroy', 'scheffler', 'hole in one', 'birdie', 'eagle', 'bogey', 'putt'],
            'fr': ['golf', 'parcours', 'trou'],
            'es': ['golf', 'hoyo'],
            'de': ['golf'],
            'ja': ['ゴルフ'],
            'zh': ['高尔夫'],
            'ko': ['골프'],
            'ar': ['غولف']
        },
        'baseball': {
            'en': ['baseball', 'mlb', 'world series', 'yankees', 'dodgers', 'red sox', 'ohtani', 'judge', 'home run', 'pitcher', 'batter', 'inning', 'strike'],
            'ja': ['野球', 'プロ野球', 'メジャーリーグ', 'ホームラン', 'ピッチャー'],
            'es': ['béisbol', 'mlb', 'jonrón', 'lanzador'],
            'ko': ['야구', 'kbo', '홈런', '투수'],
            'zh': ['棒球', '全垒打'],
            'fr': ['baseball'],
            'ar': ['بيسبول']
        },
        'hockey': {
            'en': ['ice hockey', 'nhl', 'stanley cup', 'maple leafs', 'canadiens', 'bruins', 'gretzky', 'crosby', 'mcdavid', 'puck', 'goalie', 'rink'],
            'fr': ['hockey sur glace', 'nhl', 'patinoire', 'palet'],
            'ru': ['хоккей', 'нхл', 'шайба', 'каток'],
            'sv': ['ishockey', 'shl', 'puck'],
            'fi': ['jääkiekko', 'liiga', 'kiekko'],
            'de': ['eishockey', 'del', 'puck'],
            'cs': ['lední hokej', 'extraliga'],
            'zh': ['冰球']
        },
        'volleyball': {
            'en': ['volleyball', 'fivb', 'beach volleyball', 'set', 'spike', 'block', 'serve', 'libero'],
            'fr': ['volleyball', 'volley', 'manchette', 'smash'],
            'it': ['pallavolo', 'volley', 'schiacciata', 'muro'],
            'es': ['voleibol', 'vóley', 'remate'],
            'ru': ['волейбол', 'сетка'],
            'pt': ['vôlei', 'bloqueio', 'saque'],
            'tr': ['voleybol', 'file', 'smaç'],
            'ja': ['バレーボール', 'アタック'],
            'zh': ['排球'],
            'ar': ['كرة طائرة']
        },
        'olympics': {
            'en': ['olympics', 'olympic games', 'paralympics', 'ioc', 'gold medal', 'silver medal', 'bronze medal', 'athlete', 'podium'],
            'fr': ['jeux olympiques', 'jo', 'paralympique', 'médaille', 'podium'],
            'es': ['juegos olímpicos', 'jj.oo.', 'medalla'],
            'de': ['olympische spiele', 'olympia', 'medaille'],
            'it': ['giochi olimpici', 'olimpiadi', 'medaglia'],
            'ru': ['олимпийские игры', 'олимпиада', 'медаль'],
            'zh': ['奥运会', '奥林匹克', '金牌', '银牌', '铜牌'],
            'ja': ['オリンピック', '五輪', 'メダル'],
            'ar': ['ألعاب أولمبية', 'أولمبياد', 'ميدالية'],
            'ko': ['올림픽', '메달']
        }
    },
    'tech': {
        'ai': {
            'en': ['artificial intelligence', 'ai', 'machine learning', 'deep learning', 'neural network', 'chatgpt', 'openai', 'llm', 'generative ai', 'transformer', 'bert', 'diffusion model', 'nlp', 'computer vision'],
            'fr': ['intelligence artificielle', 'ia', 'apprentissage automatique', 'réseau de neurones'],
            'ar': ['ذكاء اصطناعي', 'تعلم الآلة'],
            'es': ['inteligencia artificial', 'ia', 'aprendizaje automático'],
            'de': ['künstliche intelligenz', 'ki', 'maschinelles lernen'],
            'ru': ['искусственный интеллект', 'ии', 'машинное обучение', 'нейросеть'],
            'zh': ['人工智能', 'AI', '机器学习', '深度学习', '神经网络', '大模型'],
            'ja': ['人工知能', 'AI', '機械学習', 'ディープラーニング'],
            'pt': ['inteligência artificial', 'ia', 'aprendizado de máquina'],
            'it': ['intelligenza artificiale', 'ia', 'machine learning']
        },
        'software': {
            'en': ['software', 'programming', 'coding', 'developer', 'python', 'java', 'javascript', 'c++', 'rust', 'go', 'php', 'react', 'git', 'github', 'docker', 'kubernetes', 'linux', 'windows', 'ios', 'android', 'app', 'api', 'database', 'sql'],
            'fr': ['logiciel', 'programmation', 'code', 'développeur', 'application'],
            'ar': ['برمجيات', 'برمجة', 'تطوير', 'تطبيق', 'قاعدة بيانات'],
            'es': ['software', 'programación', 'código', 'desarrollador', 'aplicación'],
            'de': ['software', 'programmierung', 'entwickler', 'datenbank'],
            'ru': ['программное обеспечение', 'по', 'программирование', 'код', 'разработчик', 'приложение'],
            'zh': ['软件', '编程', '代码', '开发者', '程序', '数据库'],
            'ja': ['ソフトウェア', 'プログラミング', 'コード', 'アプリ'],
            'pt': ['software', 'programação', 'código', 'aplicativo']
        },
        'hardware': {
            'en': ['hardware', 'cpu', 'gpu', 'ram', 'motherboard', 'processor', 'nvidia', 'amd', 'intel', 'apple', 'samsung', 'tsmc', 'semiconductor', 'chip', 'server', 'smartphone', 'iphone', 'laptop'],
            'fr': ['matériel', 'processeur', 'carte graphique', 'puce', 'ordinateur', 'téléphone'],
            'de': ['hardware', 'prozessor', 'grafikkarte', 'chip', 'halbleiter'],
            'ru': ['оборудование', 'железо', 'процессор', 'видеокарта', 'чип'],
            'zh': ['硬件', '芯片', '处理器', '显卡', '半导体', '手机'],
            'ja': ['ハードウェア', '半導体', 'チップ', 'スマホ'],
            'ar': ['عتاد', 'حاسوب', 'هاتف', 'معالج'],
            'es': ['hardware', 'procesador', 'tarjeta gráfica', 'móvil']
        },
        'crypto': {
            'en': ['cryptocurrency', 'crypto', 'bitcoin', 'btc', 'ethereum', 'eth', 'blockchain', 'nft', 'defi', 'wallet', 'exchange', 'binance', 'coinbase', 'mining', 'token'],
            'fr': ['cryptomonnaie', 'crypto', 'chaîne de blocs', 'minage'],
            'es': ['criptomoneda', 'cripto', 'cadena de bloques'],
            'de': ['kryptowährung', 'blockchain', 'mining'],
            'ru': ['криптовалюта', 'крипта', 'биткоин', 'блокчейн', 'майнинг'],
            'zh': ['加密货币', '比特币', '以太坊', '区块链', '挖矿'],
            'ja': ['仮想通貨', '暗号資産', 'ビットコイン', 'ブロックチェーン'],
            'ar': ['عملة رقمية', 'عملة مشفرة', 'بتكوين', 'بلوك تشين']
        }
    },
    'politics': {
        'elections': {
            'en': ['election', 'vote', 'ballot', 'poll', 'campaign', 'candidate', 'voter', 'turnout', 'electoral college', 'primary', 'debate'],
            'fr': ['élection', 'vote', 'scrutin', 'campagne', 'candidat', 'sondage'],
            'es': ['elección', 'voto', 'urna', 'campaña', 'candidato', 'encuesta'],
            'de': ['wahl', 'abstimmung', 'wahlkampf', 'kandidat', 'umfrage'],
            'ru': ['выборы', 'голосование', 'избиратель', 'кандидат', 'опрос'],
            'ar': ['انتخابات', 'تصويت', 'اقتراع', 'حملة', 'مرشح'],
            'zh': ['选举', '投票', '竞选', '候选人', '民调'],
            'ja': ['選挙', '投票', '候補者'],
            'pt': ['eleição', 'voto', 'campanha', 'candidato'],
            'it': ['elezione', 'voto', 'sondaggio', 'candidato']
        },
        'conflict': {
            'en': ['war', 'conflict', 'army', 'military', 'navy', 'air force', 'troops', 'soldier', 'battle', 'invasion', 'missile', 'bomb', 'peace', 'treaty', 'ceasefire', 'gaza', 'ukraine', 'russia', 'israel', 'palestine'],
            'fr': ['guerre', 'conflit', 'armée', 'militaire', 'soldat', 'bataille', 'paix', 'traité'],
            'ar': ['حرب', 'صراع', 'جيش', 'عسكري', 'جندي', 'معركة', 'سلام', 'هدنة', 'فلسطين', 'غزة'],
            'es': ['guerra', 'conflicto', 'ejército', 'militar', 'soldado', 'batalla', 'paz'],
            'ru': ['война', 'конфликт', 'армия', 'военный', 'солдат', 'битва', 'мир'],
            'de': ['krieg', 'konflikt', 'armee', 'militär', 'soldat', 'schlacht', 'frieden'],
            'zh': ['战争', '冲突', '军队', '军事', '士兵', '战役', '和平'],
            'ja': ['戦争', '紛争', '軍', '兵士', '平和'],
            'uk': ['війна', 'армія', 'військовий', 'солдат', 'битва', 'мир']
        },
        'diplomacy': {
            'en': ['diplomacy', 'diplomat', 'ambassador', 'embassy', 'foreign affairs', 'summit', 'g7', 'g20', 'united nations', 'un', 'eu', 'nato', 'treaty', 'agreement', 'sanctions'],
            'fr': ['diplomatie', 'diplomate', 'ambassadeur', 'ambassade', 'sommet', 'onu', 'ue', 'otan'],
            'ar': ['دبلوماسية', 'سفير', 'سفارة', 'قمة', 'الأمم المتحدة', 'الاتحاد الأوروبي'],
            'es': ['diplomacia', 'embajador', 'embajada', 'cumbre', 'onu', 'ue', 'otan'],
            'de': ['diplomatie', 'botschafter', 'botschaft', 'gipfel', 'uno', 'eu', 'nato'],
            'ru': ['дипломатия', 'посол', 'посольство', 'саммит', 'оон', 'ес', 'нато'],
            'zh': ['外交', '大使', '使馆', '峰会', '联合国', '欧盟'],
            'ja': ['外交', '大使', '大使館', 'サミット', '国連']
        }
    }
}

# Mapping to merge detailed topics into main categories
TOPIC_MERGE_MAP = {
    'sport_football': 'sport',
    'sport_other': 'sport',
    'politics_conflict': 'politics',
    'politics_usa': 'politics',
    'politics_europe': 'politics',
    'politics_international': 'politics',
    'tech_general': 'tech',
    'tech_ai': 'tech',
}


def extract_topic(title, comment=None):
    """
    Extracts topic and subtype from title/comment.
    
    Returns: tuple (main_topic: str, subtype: str or None)
    
    Classification Order:
    1. Keyword matching on TITLE (highest priority - content topics)
    2. Keyword matching on COMMENT (secondary - often contains topic hints)
    3. Meta/Wikidata detection (only for remaining 'other' items)
    4. Subtype detection within matched topic
    """
    raw_topic = 'other'
    
    # Clean title for matching
    title_lower = title.lower() if title else ''
    title_clean = " " + re.sub(r'[^\w\s]', ' ', title_lower) + " " if title else ''
    
    # Combined text for subtype detection
    combined_text = title_lower
    
    # --- STEP 1: KEYWORD MATCHING (TITLE) ---
    if title:
        raw_topic = _match_keywords(title_lower, title_clean)
    
    # --- STEP 2: KEYWORD MATCHING (COMMENT) ---
    if raw_topic == 'other' and comment:
        comment_lower = comment.lower()
        comment_clean = " " + re.sub(r'[^\w\s]', ' ', comment_lower) + " "
        raw_topic = _match_keywords(comment_lower, comment_clean)
        combined_text = title_lower + " " + comment_lower
    
    # --- STEP 3: META/WIKIDATA FALLBACK (only for remaining 'other') ---
    if raw_topic == 'other' and title:
        # Check for namespace prefixes (User:, Talk:, File:, etc.)
        if ':' in title:
            parts = title.split(':', 1)
            prefix = parts[0].lower().strip()
            if prefix in META_PREFIXES or 'talk' in prefix:
                return ('meta', None)
        
        # Check for Wikidata IDs (Q followed by numbers)
        if re.match(r'^Q\d+$', title):
            return ('wikidata', None)
        
        # Check for "List of" patterns
        list_patterns = [
            ' list of ', ' liste ', ' lista ', ' index of ', ' 列表 ', ' список ',
            ' seznam ', ' luettelo ', ' listan ', ' daftar ', ' danh sách '
        ]
        if any(x in title_clean for x in list_patterns):
            return ('meta', None)
    
    # --- STEP 4: MERGE TOPIC AND DETECT SUBTYPE ---
    main_topic = TOPIC_MERGE_MAP.get(raw_topic, raw_topic)
    subtype = _detect_subtype(main_topic, combined_text)
    
    return (main_topic, subtype)


def _match_keywords(text_lower, text_clean):
    """Helper for matching keywords against a text string"""
    for topic, lang_dict in TOPIC_KEYWORDS.items():
        for lang_code, keywords in lang_dict.items():
            for keyword in keywords:
                # Relaxed matching for inflected languages
                # For Asian languages (no spaces), use substring
                if lang_code in ['zh', 'ja', 'ko', 'vi', 'th']: 
                    if keyword in text_lower:
                        return topic
                else:
                    # For European languages, " " + kw + " " is too strict for inflections (e.g. Polish cases)
                    # We relax to simple substring for long keywords (>3 chars) to catch declensions
                    if len(keyword) > 3:
                         if keyword in text_lower:
                             return topic
                    else:
                         # Short words stay strict to avoid false positives (e.g. " in ", " on ")
                         if f" {keyword} " in text_clean:
                             return topic
    return 'other'


def _detect_subtype(main_topic, text_lower):
    """
    Detect subtype within a main topic category.
    Returns: subtype name or None if not found
    """
    if main_topic not in SUBTYPE_KEYWORDS:
        return None
    
    subtypes = SUBTYPE_KEYWORDS[main_topic]
    for subtype_name, lang_dict in subtypes.items():
        for lang_code, keywords in lang_dict.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return subtype_name
    
    return None


# ============================================
# ANALYSIS & VERIFICATION SCRIPT
# ============================================
def analyze_taxonomy():
    import json
    import logging
    import requests
    from collections import Counter
    
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    logger = logging.getLogger(__name__)

    url = 'https://stream.wikimedia.org/v2/stream/recentchange'
    logger.info("Connecting to Wikipedia Stream for taxonomy analysis...")
    
    headers = {'User-Agent': 'WikipediaBigDataMLBot/1.0 (contact@example.com)'}
    
    try:
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()
    except Exception as e:
        logger.error(f"Failed to connect: {e}")
        return

    total_count = 0
    other_count = 0
    other_titles = []
    subtype_stats = {}
    TARGET_EVENTS = 200
    
    logger.info(f"Collecting {TARGET_EVENTS} events...")
    
    for line in response.iter_lines():
        if not line: continue
        decoded_line = line.decode('utf-8')
        if decoded_line.startswith('data: '):
            try:
                change = json.loads(decoded_line[6:])
                if change.get('type') == 'edit':
                    title = change['title']
                    comment = change.get('comment', '')
                    namespace = change.get('namespace')
                    
                    if namespace is not None and namespace != 0:
                        topic = 'meta'
                        subtype = None
                    else:
                        topic, subtype = extract_topic(title, comment)
                    
                    # Track subtype stats
                    if subtype:
                        subtype_stats[subtype] = subtype_stats.get(subtype, 0) + 1
                    
                    total_count += 1
                    if topic == 'other':
                        other_count += 1
                        other_titles.append(f"{title} | {comment}")
                    
                    if total_count % 20 == 0:
                        print(f"Processed {total_count} events... (Other: {other_count/total_count:.1%})")
                    if total_count >= TARGET_EVENTS:
                        break
            except (ValueError, KeyError): pass

    # RESULTS
    with open('analysis_results.txt', 'w', encoding='utf-8') as f:
        f.write(f"TAXONOMY ANALYSIS ({total_count} events)\n")
        other_pct = (other_count / total_count) * 100 if total_count > 0 else 0
        f.write(f"Other Category: {other_pct:.1f}%\n")
        f.write(f"Classified:     {100 - other_pct:.1f}%\n\n")
        f.write("Candidate Keywords:\n")
        all_words = []
        ignore = {'the', 'of', 'in', 'and', 'a', 'to', 'for', 'on', 'with', 'at', 'by', 'from'}
        for t in other_titles:
            words = re.findall(r'\w+', t.lower())
            for w in words:
                if len(w) > 3 and w not in ignore: all_words.append(w)
        for w, c in Counter(all_words).most_common(20):
            f.write(f"{w}: {c}\n")
        f.write("\nSample 'Other' Titles:\n")
        for t in other_titles[:50]: f.write(f"- {t}\n")
    
    print(f"\nAnalysis complete! Results saved (Other: {other_pct:.1f}%)")

if __name__ == "__main__":
    analyze_taxonomy()
