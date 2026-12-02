# Normalize and patch app.py
with open('app.py', 'r', encoding='utf-8') as f:
    app_text = f.read().replace('\r\n', '\n')

old_app_block = """    for sent in sentences:
        sent_lower = sent.lower()

        sentence_shared_time = None
        sent_tail_time_m = re.search(r'(?:prepared|cooked|made|all|baked)\s*(?:about|around)?\s*(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\s*$', sent_lower)
        if sent_tail_time_m:
            raw_t = float(sent_tail_time_m.group(1))
            if 'min' in sent_tail_time_m.group(0):
                sentence_shared_time = round(raw_t / 60.0, 2)
            else:
                sentence_shared_time = raw_t

        clauses = re.split(r'[,;]|\band\b|\balso\b|\bplus\b', sent, flags=re.IGNORECASE)
        for clause in clauses:
            clause_clean = clause.strip()
            if not clause_clean:
                continue

            cleaned_check = re.sub(r'\b(?:\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago|half\s*an?\s*hour|30\s*mins?|room\s*temp(?:erature)?|refrigerat(?:or|ed)?|fridge|cold\s*storage|frozen|hot\s*holding|cooked|prepared|made|stored|kept|freshly|just|about|at|donating|have|with|we|there|are|i|got|baked)\b', '', clause_clean, flags=re.IGNORECASE).strip()
            if not cleaned_check or cleaned_check.lower() in NON_FOOD_STOPWORDS:
                continue

            clause_hours = parse_time_from_str(clause_clean) or sentence_shared_time or data.get('hours_ago')
            clause_storage = parse_storage_from_str(clause_clean) or data.get('storage_condition')

            clause_for_qty = re.sub(r'\b\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b', '', clause_clean, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:half\s*an?\s*hour|30\s*mins?(?:\s*ago)?|freshly|just\s*now|just\s*cooked|freshly\s*prepared)\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:kept\s*at\s*)?room\s*temp(?:erature)?\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:kept\s*in\s*|in\s*)?(?:refrigerat(?:or|ed)?|fridge|cold\s*storage|frozen|hot\s*holding)\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'^\s*(?:we\s+have|there\s+are|we\s+got|i\s+have|donating|we\s+are\s+donating)\s+', '', clause_for_qty, flags=re.IGNORECASE)

            sub_parts = re.split(r'\bwith\b', clause_for_qty, flags=re.IGNORECASE)

            for sub_p in sub_parts:
                seg_clean = sub_p.strip()
                if not seg_clean or seg_clean.lower() in NON_FOOD_STOPWORDS:
                    continue

                seg_clean = re.sub(r'^\s*(?:we\s+have|there\s+are|we\s+got|i\s+have|donating|we\s+are\s+donating)\s+', '', seg_clean, flags=re.IGNORECASE).strip()

                # 1. Check unit
                u_m = re.search(unit_regex, seg_clean, re.IGNORECASE)
                seg_u = 'plates'
                if u_m:
                    raw_u = u_m.group(0).lower()
                    if 'kg' in raw_u or 'kilo' in raw_u: seg_u = 'kg'
                    elif 'serv' in raw_u or 'meal' in raw_u: seg_u = 'servings'
                    elif 'piec' in raw_u or 'pc' in raw_u: seg_u = 'pieces'
                    elif 'box' in raw_u or 'carton' in raw_u: seg_u = 'boxes'
                    elif 'packet' in raw_u: seg_u = 'packets'
                    elif 'tray' in raw_u: seg_u = 'trays'
                    elif 'container' in raw_u: seg_u = 'containers'
                    else: seg_u = 'plates'

                # 2. Check quantity
                q_m = re.search(r'(\d+(?:\.\d+)?)', seg_clean)
                seg_q = 1
                if q_m:
                    raw_q = float(q_m.group(1))
                    seg_q = int(raw_q) if raw_q.is_integer() else raw_q

                # 3. Universal Grammatical Noun Phrase Isolation
                clean_dish = re.sub(r'\b\d+(?:\.\d+)?\b', '', seg_clean)
                clean_dish = re.sub(unit_regex, '', clean_dish, flags=re.IGNORECASE)
                clean_dish = re.sub(r'\bof\b', '', clean_dish, flags=re.IGNORECASE)
                
                # Strip common adjective prefixes iteratively
                while True:
                    new_dish = re.sub(r'^(?:we\s+have|i\s+have|there\s+are|donating|fresh|freshly|hot|cold|cooked|some|surplus|about|leftover|leftovers|baked|steamed|fried|artisanal|homemade|made|excess)\s+', '', clean_dish.strip(), flags=re.IGNORECASE).strip()
                    if new_dish == clean_dish:
                        break
                    clean_dish = new_dish"""

new_app_block = """    for sent in sentences:
        sent_lower = sent.lower()

        # Sentence-level time & storage scoping (accurately scoped to each sentence)
        sentence_shared_time = parse_time_from_str(sent)
        sentence_shared_storage = parse_storage_from_str(sent)

        clauses = re.split(r'[,;]|\band\b|\balso\b|\bplus\b', sent, flags=re.IGNORECASE)
        for clause in clauses:
            clause_clean = clause.strip()
            if not clause_clean:
                continue

            cleaned_check = re.sub(r'\b(?:\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago|half\s*an?\s*hour|30\s*mins?|room\s*temp(?:erature)?|refrigerat(?:or|ed)?|fridge|cold\s*storage|frozen|hot\s*holding|cooked|prepared|made|stored|kept|freshly|just|about|at|donating|have|with|we|there|are|i|got|baked|want\s+to\s+donate|want\s+to|would\s+like\s+to)\b', '', clause_clean, flags=re.IGNORECASE).strip()
            if not cleaned_check or cleaned_check.lower() in NON_FOOD_STOPWORDS:
                continue

            clause_hours = parse_time_from_str(clause_clean) or sentence_shared_time or data.get('hours_ago')
            clause_storage = parse_storage_from_str(clause_clean) or sentence_shared_storage or data.get('storage_condition') or 'Room Temperature'

            clause_for_qty = re.sub(r'\b\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b', '', clause_clean, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:half\s*an?\s*hour|30\s*mins?(?:\s*ago)?|freshly|just\s*now|just\s*cooked|freshly\s*prepared)\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:kept\s*at\s*)?room\s*temp(?:erature)?\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'\b(?:kept\s*in\s*|in\s*)?(?:refrigerat(?:or|ed)?|fridge|cold\s*storage|frozen|hot\s*holding)\b', '', clause_for_qty, flags=re.IGNORECASE)
            clause_for_qty = re.sub(r'^\s*(?:i\s+want\s+to\s+donate|we\s+want\s+to\s+donate|want\s+to\s+donate|i\s+would\s+like\s+to\s+donate|we\s+would\s+like\s+to\s+donate|i\s+want\s+to|we\s+want\s+to|we\s+have|there\s+are|we\s+got|i\s+have|donating|we\s+are\s+donating)\s+', '', clause_for_qty, flags=re.IGNORECASE)

            sub_parts = re.split(r'\bwith\b', clause_for_qty, flags=re.IGNORECASE)

            for sub_p in sub_parts:
                seg_clean = sub_p.strip()
                if not seg_clean or seg_clean.lower() in NON_FOOD_STOPWORDS:
                    continue

                seg_clean = re.sub(r'^\s*(?:i\s+want\s+to\s+donate|we\s+want\s+to\s+donate|want\s+to\s+donate|i\s+would\s+like\s+to\s+donate|we\s+would\s+like\s+to\s+donate|i\s+want\s+to|we\s+want\s+to|we\s+have|there\s+are|we\s+got|i\s+have|donating|we\s+are\s+donating)\s+', '', seg_clean, flags=re.IGNORECASE).strip()

                # 1. Check unit
                u_m = re.search(unit_regex, seg_clean, re.IGNORECASE)
                seg_u = 'plates'
                if u_m:
                    raw_u = u_m.group(0).lower()
                    if 'kg' in raw_u or 'kilo' in raw_u: seg_u = 'kg'
                    elif 'serv' in raw_u or 'meal' in raw_u: seg_u = 'servings'
                    elif 'piec' in raw_u or 'pc' in raw_u: seg_u = 'pieces'
                    elif 'box' in raw_u or 'carton' in raw_u: seg_u = 'boxes'
                    elif 'packet' in raw_u: seg_u = 'packets'
                    elif 'tray' in raw_u: seg_u = 'trays'
                    elif 'container' in raw_u: seg_u = 'containers'
                    else: seg_u = 'plates'

                # 2. Check quantity
                q_m = re.search(r'(\d+(?:\.\d+)?)', seg_clean)
                seg_q = 1
                if q_m:
                    raw_q = float(q_m.group(1))
                    seg_q = int(raw_q) if raw_q.is_integer() else raw_q

                # 3. Universal Grammatical Noun Phrase Isolation
                clean_dish = re.sub(r'\b\d+(?:\.\d+)?\b', '', seg_clean)
                clean_dish = re.sub(unit_regex, '', clean_dish, flags=re.IGNORECASE)
                clean_dish = re.sub(r'\bof\b', '', clean_dish, flags=re.IGNORECASE)
                
                # Strip common conversational and adjective prefixes iteratively
                while True:
                    new_dish = re.sub(r'^(?:i\s+want\s+to\s+donate|we\s+want\s+to\s+donate|want\s+to\s+donate|i\s+would\s+like\s+to\s+donate|we\s+would\s+like\s+to\s+donate|i\s+want\s+to|we\s+want\s+to|we\s+have|i\s+have|there\s+are|donating|fresh|freshly|hot|cold|cooked|some|surplus|about|leftover|leftovers|baked|steamed|fried|artisanal|homemade|made|excess)\s+', '', clean_dish.strip(), flags=re.IGNORECASE).strip()
                    if new_dish == clean_dish:
                        break
                    clean_dish = new_dish"""

if old_app_block in app_text:
    app_text = app_text.replace(old_app_block, new_app_block)
    with open('app.py', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(app_text)
    print('SUCCESS: app.py updated!')
else:
    print('ERROR: old_app_block not found in app.py')

# Normalize and patch js/voice-autofill.js
with open('js/voice-autofill.js', 'r', encoding='utf-8') as f:
    js_text = f.read().replace('\r\n', '\n')

old_js_block = """        for (const sent of sentences) {
            const sentTrim = sent.trim();
            if (!sentTrim) continue;
            const sentLower = sentTrim.toLowerCase();

            // Shared sentence-ending time (e.g. "...all cooked 2 hours ago")
            let sentenceSharedTime = null;
            const sentTailMatch = sentLower.match(/(?:prepared|cooked|made|all)\s*(?:about|around)?\s*(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\s*ago\s*$/);
            if (sentTailMatch) {
                sentenceSharedTime = parseFloat(sentTailMatch[1]);
            }

            const NON_FOOD_WORDS = new Set([
                'cooked', 'stored', 'prepared', 'made', 'kept', 'fresh', 'freshly', 'hot', 'cold',
                'room', 'temperature', 'refrigerated', 'frozen', 'holding', 'food', 'items', 'meals',
                'portion', 'quantity', 'plate', 'plates', 'kg', 'hours', 'hour', 'hrs', 'ago', 'min', 'mins',
                'minutes', 'minute', 'time', 'storage', 'pickup', 'delivery', 'donor', 'we', 'have', 'all', 'at',
                'donating', 'donate', 'donation', 'minutes ago', 'hours ago'
            ]);

            // Split sentence by commas, semicolons, and conjunctions ('and', 'also', 'plus')
            const clauses = sentTrim.split(/[,;]|\band\b|\balso\b|\bplus\b/i);
            for (const clause of clauses) {
                const clauseClean = clause.strip ? clause.strip() : clause.trim();
                if (!clauseClean) continue;

                // Check if clause is purely metadata with no food
                const cleanedCheck = clauseClean.replace(/\\b(?:\\d+(?:\\.\\d+)?\\s*(?:hours?|hrs?|minutes?|mins?)\\s*ago|half\\s*an?\\s*hour|30\\s*mins?|room\\s*temp(?:erature)?|refrigerat(?:or|ed)?|fridge|cold\\s*storage|frozen|hot\\s*holding|cooked|prepared|made|stored|kept|freshly|just|about|at|donating|have|with)\\b/gi, '').trim().toLowerCase();
                if (!cleanedCheck || NON_FOOD_WORDS.has(cleanedCheck)) {
                    continue;
                }

                // Extract time & storage specific to this clause
                const clauseHours = parseTimeFromStr(clauseClean) || sentenceSharedTime || hoursAgo;
                const clauseStorage = parseStorageFromStr(clauseClean) || data.storage_condition;

                // Strip time and storage phrases so numbers never collide with food quantity
                let clauseForQty = clauseClean.replace(/\\b\\d+(?:\\.\\d+)?\\s*(?:hours?|hrs?|minutes?|mins?)\\s*ago\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:half\\s*an?\\s*hour|30\\s*mins?(?:\\s*ago)?|freshly|just\\s*now|just\\s*cooked|freshly\\s*prepared)\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:kept\\s*at\\s*)?room\\s*temp(?:erature)?\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:kept\\s*in\\s*|in\\s*)?(?:refrigerat(?:or|ed)?|fridge|cold\\s*storage|frozen|hot\\s*holding)\\b/gi, '');
                clauseForQty = clauseForQty.replace(/^\\s*donating\\s+/gi, '');

                // Check if this clause contains multiple foods connected by 'with' (e.g. '15 dosas with chutney')
                const subParts = clauseForQty.split(/\\bwith\\b/i);

                for (const subP of subParts) {
                    let s = subP.trim();
                    if (!s || NON_FOOD_WORDS.has(s.toLowerCase())) continue;

                    s = s.replace(/^\\s*(?:we\\s+have|there\\s+are|we\\s+got|i\\s+have|donating|we\\s+are\\s+donating)\\s+/gi, '').trim();"""

new_js_block = """        for (const sent of sentences) {
            const sentTrim = sent.trim();
            if (!sentTrim) continue;

            // Sentence-level time & storage scoping
            const sentenceSharedTime = parseTimeFromStr(sentTrim);
            const sentenceSharedStorage = parseStorageFromStr(sentTrim);

            const NON_FOOD_WORDS = new Set([
                'cooked', 'stored', 'prepared', 'made', 'kept', 'fresh', 'freshly', 'hot', 'cold',
                'room', 'temperature', 'refrigerated', 'frozen', 'holding', 'food', 'items', 'meals',
                'portion', 'quantity', 'plate', 'plates', 'kg', 'hours', 'hour', 'hrs', 'ago', 'min', 'mins',
                'minutes', 'minute', 'time', 'storage', 'pickup', 'delivery', 'donor', 'we', 'have', 'all', 'at',
                'donating', 'donate', 'donation', 'minutes ago', 'hours ago', 'want to donate', 'want to', 'like to'
            ]);

            // Split sentence by commas, semicolons, and conjunctions ('and', 'also', 'plus')
            const clauses = sentTrim.split(/[,;]|\band\b|\balso\b|\bplus\b/i);
            for (const clause of clauses) {
                const clauseClean = clause.strip ? clause.strip() : clause.trim();
                if (!clauseClean) continue;

                // Check if clause is purely metadata with no food
                const cleanedCheck = clauseClean.replace(/\\b(?:\\d+(?:\\.\\d+)?\\s*(?:hours?|hrs?|minutes?|mins?)\\s*ago|half\\s*an?\\s*hour|30\\s*mins?|room\\s*temp(?:erature)?|refrigerat(?:or|ed)?|fridge|cold\\s*storage|frozen|hot\\s*holding|cooked|prepared|made|stored|kept|freshly|just|about|at|donating|have|with|want\\s+to\\s+donate|want\\s+to|like\\s+to)\\b/gi, '').trim().toLowerCase();
                if (!cleanedCheck || NON_FOOD_WORDS.has(cleanedCheck)) {
                    continue;
                }

                // Extract time & storage specific to this clause or inherit from current sentence
                const clauseHours = parseTimeFromStr(clauseClean) || sentenceSharedTime || hoursAgo;
                const clauseStorage = parseStorageFromStr(clauseClean) || sentenceSharedStorage || data.storage_condition || 'Room Temperature';

                // Strip time and storage phrases so numbers never collide with food quantity
                let clauseForQty = clauseClean.replace(/\\b\\d+(?:\\.\\d+)?\\s*(?:hours?|hrs?|minutes?|mins?)\\s*ago\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:half\\s*an?\\s*hour|30\\s*mins?(?:\\s*ago)?|freshly|just\\s*now|just\\s*cooked|freshly\\s*prepared)\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:kept\\s*at\\s*)?room\\s*temp(?:erature)?\\b/gi, '');
                clauseForQty = clauseForQty.replace(/\\b(?:kept\\s*in\\s*|in\\s*)?(?:refrigerat(?:or|ed)?|fridge|cold\\s*storage|frozen|hot\\s*holding)\\b/gi, '');
                clauseForQty = clauseForQty.replace(/^\\s*(?:i\\s+want\\s+to\\s+donate|we\\s+want\\s+to\\s+donate|want\\s+to\\s+donate|i\\s+would\\s+like\\s+to\\s+donate|we\\s+would\\s+like\\s+to\\s+donate|i\\s+want\\s+to|we\\s+want\\s+to|we\\s+have|there\\s+are|we\\s+got|i\\s+have|donating|we\\s+are\\s+donating)\\s+/gi, '');

                // Check if this clause contains multiple foods connected by 'with' (e.g. '15 dosas with chutney')
                const subParts = clauseForQty.split(/\\bwith\\b/i);

                for (const subP of subParts) {
                    let s = subP.trim();
                    if (!s || NON_FOOD_WORDS.has(s.toLowerCase())) continue;

                    s = s.replace(/^\\s*(?:i\\s+want\\s+to\\s+donate|we\\s+want\\s+to\\s+donate|want\\s+to\\s+donate|i\\s+would\\s+like\\s+to\\s+donate|we\\s+would\\s+like\\s+to\\s+donate|i\\s+want\\s+to|we\\s+want\\s+to|we\\s+have|there\\s+are|we\\s+got|i\\s+have|donating|we\\s+are\\s+donating)\\s+/gi, '').trim();"""

if old_js_block in js_text:
    js_text = js_text.replace(old_js_block, new_js_block)
    with open('js/voice-autofill.js', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(js_text)
    print('SUCCESS: js/voice-autofill.js updated!')
else:
    print('ERROR: old_js_block not found in js/voice-autofill.js')
