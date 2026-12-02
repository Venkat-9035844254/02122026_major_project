/**
 * Jivahar AI Voice Auto-Fill
 * Activated via the microphone button on the donor page.
 * Reveals a dedicated card with "Start Record", "Stop", and "Auto Fill" buttons.
 * Transcribes donor voice live using Web Speech API and extracts form fields via AI/NLP.
 */
(function () {
    'use strict';

    function formatLocalDateTime(d) {
        const pad = n => String(n).padStart(2, '0');
        return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
    }


    const candidateEndpoints = [
        (typeof API_BASE !== 'undefined' ? `${API_BASE}/ai/parse-voice-form` : '/api/ai/parse-voice-form'),
        '/api/ai/parse-voice-form',
        'http://127.0.0.1:5000/api/ai/parse-voice-form'
    ];

    let recognition = null;
    let isListening = false;
    let finalTranscript = '';

    function mergeSpeechSegments(base, addition) {
        base = (base || '').trim();
        addition = (addition || '').trim();
        if (!base) return addition;
        if (!addition) return base;

        const bLow = base.toLowerCase();
        const aLow = addition.toLowerCase();

        // Exact match or suffix match
        if (bLow === aLow || bLow.endsWith(aLow)) return base;
        
        // If addition contains all of base
        if (aLow.includes(bLow)) return addition;

        // If base already contains addition near the end
        if (bLow.includes(aLow)) return base;

        const bWords = base.split(/\s+/);
        const aWords = addition.split(/\s+/);

        const maxK = Math.min(bWords.length, aWords.length);
        for (let k = maxK; k > 0; k--) {
            const bSlice = bWords.slice(-k).map(w => w.toLowerCase()).join(' ');
            const aSlice = aWords.slice(0, k).map(w => w.toLowerCase()).join(' ');
            if (bSlice === aSlice) {
                return bWords.concat(aWords.slice(k)).join(' ');
            }
        }

        return base + ' ' + addition;
    }

    function cleanTranscriptDuplicates(text) {
        if (!text) return '';
        let cleaned = text.trim();

        // Clean single repeated words: '15 15' -> '15', 'biryani biryani' -> 'biryani'
        cleaned = cleaned.replace(/\b([a-zA-Z0-9]+)(\s+\1\b)+/gi, '$1');

        // Clean 2-word repeated phrases: 'vegetable biryani vegetable biryani' -> 'vegetable biryani'
        cleaned = cleaned.replace(/\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+/gi, '$1');

        // Clean 3-word repeated phrases: '15 plates of 15 plates of' -> '15 plates of'
        cleaned = cleaned.replace(/\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+/gi, '$1');

        // Clean 4-word repeated phrases
        cleaned = cleaned.replace(/\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+/gi, '$1');

        // Normalize whitespace
        cleaned = cleaned.replace(/\s+/g, ' ').trim();
        return cleaned;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    function initSpeechRecognition(onResultCallback, onEndCallback) {
        if (!SpeechRecognition) {
            console.warn("Web Speech API is not supported in this browser.");
            return null;
        }
        const rec = new SpeechRecognition();
        rec.continuous = true;
        rec.interimResults = true;
        rec.lang = (window.JivaharI18n && window.JivaharI18n.getVoiceLocale) ? window.JivaharI18n.getVoiceLocale() : 'en-IN';

        rec.onstart = function () {
            isListening = true;
        };

        rec.onresult = function (event) {
            let finalStr = '';
            let interimStr = '';

            // Cleanly reconstruct per-packet to prevent mobile browser accumulator duplication
            for (let i = 0; i < event.results.length; ++i) {
                const item = event.results[i];
                if (!item || !item[0]) continue;
                const transcript = (item[0].transcript || '').trim();
                if (!transcript) continue;

                if (item.isFinal) {
                    finalStr = mergeSpeechSegments(finalStr, transcript);
                } else {
                    interimStr = mergeSpeechSegments(interimStr, transcript);
                }
            }

            let fullText = mergeSpeechSegments(finalStr, interimStr).trim();
            fullText = cleanTranscriptDuplicates(fullText);

            if (typeof onResultCallback === 'function') {
                onResultCallback(fullText);
            }
        };

        rec.onerror = function (event) {
            console.warn("Speech recognition error:", event.error);
            const statusEl = document.getElementById('vcard-popup-status');
            if (event.error === 'not-allowed' && statusEl) {
                statusEl.innerHTML = '<span style="color:#dc2626;">Microphone access denied. You can type directly into the box.</span>';
            }
        };

        rec.onend = function () {
            isListening = false;
            if (typeof onEndCallback === 'function') {
                onEndCallback();
            }
        };

        return rec;
    }

    // Client-side NLP fallback engine for zero downtime and multi-port support
    function clientSideParseVoiceTranscript(text) {
        const t = cleanTranscriptDuplicates((text || '').trim());
        const tLower = t.toLowerCase();
        const data = { notes: t };

        // 1. Phone number
        const phoneMatch = t.match(/(?:\+?91[\s-]?)?([6-9]\d{9})\b/) || t.match(/\b(\d{10})\b/);
        if (phoneMatch) {
            data.contact_phone = phoneMatch[1];
            data.phone = phoneMatch[1];
        }

        // 2. Email
        const emailMatch = t.match(/([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)/);
        if (emailMatch) data.email = emailMatch[1];

        // 3. Vehicle constraints
        if (tLower.match(/four\s*wheeler|4\s*wheeler|car|van|truck/)) data.vehicle_constraints = 'Four Wheeler Required';
        else data.vehicle_constraints = 'Two Wheeler Suitable';
        data.special_transport = tLower.includes('special transport') || tLower.includes('refrigerated van') ? 'yes' : 'no';

        // 4. Pickup address
        const addrMatch = t.match(/(?:pickup\s*(?:from|at|location)?|address\s*(?:is)?|location\s*(?:is)?)\s*[:]?\s*([^,.\n]+(?:,[^,.\n]+){0,2})/i);
        if (addrMatch) {
            const cleanAddr = addrMatch[1].replace(/\s+(?:contact|call|phone|mobile).*$/i, '').trim();
            if (cleanAddr.length > 3) data.pickup_address = cleanAddr;
        }

        // 5. Contact person
        const nameMatch = t.match(/(?:contact\s*(?:person|name)?|name\s*(?:is)?)\s*[:]?\s*([A-Za-z\s]{2,25}?)(?:\s+(?:at|phone|mobile|\d)|\.|$|,)/i);
        if (nameMatch) {
            const cName = nameMatch[1].trim();
            if (!['person', 'number', 'donor'].includes(cName.toLowerCase())) {
                data.contact_name = cName.split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
                data.name = data.contact_name;
            }
        }

        // 6. Positive-Anchor Multi-Item Extraction
        const canonicalNames = {
            'dosas': 'Dosa', 'dosa': 'Dosa',
            'idlis': 'Idli', 'idli': 'Idli',
            'vadas': 'Vada', 'vada': 'Vada',
            'chapatis': 'Chapathi', 'chapathis': 'Chapathi', 'chapati': 'Chapathi',
            'rotis': 'Roti', 'roti': 'Roti',
            'puris': 'Puri', 'puri': 'Puri', 'poori': 'Puri', 'pooris': 'Puri',
            'laddus': 'Laddu', 'laddu': 'Laddu',
            'bananas': 'Banana', 'banana': 'Banana',
            'fruit salad': 'Mixed Fruit Salad',
            'dal': 'Dal', 'dhal': 'Dal', 'daal': 'Dal',
            'plain rice': 'Plain Rice', 'rice': 'Rice',
            'chutney': 'Chutney', 'chutneys': 'Chutney', 'coconut chutney': 'Coconut Chutney',
            'sambar': 'Sambar',
            'biryani': 'Biryani', 'chicken biryani': 'Chicken Biryani', 'vegetable biryani': 'Vegetable Biryani', 'veg biryani': 'Vegetable Biryani',
            'vegetable pulao': 'Vegetable Pulao', 'veg pulao': 'Vegetable Pulao', 'pulao': 'Vegetable Pulao', 'pulav': 'Vegetable Pulao'
        };

        function parseTimeFromStr(sStr) {
            const sLow = sStr.toLowerCase();
            const tmH = sLow.match(/(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\s*ago/);
            if (tmH) return parseFloat(tmH[1]);
            const tmM = sLow.match(/(\d+(?:\.\d+)?)\s*(?:minutes?|mins?)\s*ago/);
            if (tmM) return Math.round((parseFloat(tmM[1]) / 60.0) * 100) / 100;
            if (sLow.includes('half an hour') || sLow.includes('30 min')) return 0.5;
            if (sLow.includes('just cooked') || sLow.includes('freshly') || sLow.includes('just now')) return 0.25;
            if (sLow.includes('1 hour') || sLow.includes('an hour')) return 1.0;
            if (sLow.includes('2 hour')) return 2.0;
            if (sLow.includes('3 hour')) return 3.0;
            if (sLow.includes('4 hour')) return 4.0;
            return null;
        }

        function parseStorageFromStr(sStr) {
            const sLow = sStr.toLowerCase();
            if (sLow.match(/refrigerat|fridge|cold\s*storage|chilled/)) return 'Refrigerated';
            if (sLow.match(/\b(?:frozen|freezer|ice)\b/)) return 'Frozen';
            if (sLow.match(/hot\s*holding|hot|warm|insulated|steaming/)) return 'Hot Holding';
            if (sLow.match(/room\s*temp|covered\s*container/)) return 'Room Temperature';
            return null;
        }

        const unitPattern = /\b(liters?|litres?|kilograms?|kgs?|plates?|servings?|pieces?|pcs?|boxes?|packets?|trays?|containers?|meals?|portions?)\b/i;

        const sentences = t.split(/[.!\n\r]+/);
        const parsedItems = [];

        for (const sent of sentences) {
            const sentTrim = sent.trim();
            if (!sentTrim) continue;

            const sTime = parseTimeFromStr(sentTrim) || 1.0;
            const sStorage = parseStorageFromStr(sentTrim) || 'Room Temperature';

            let sClean = sentTrim;
            sClean = sClean.replace(/(?:,\s*|\s+)(?:along with|and also|plus|and)\s+(?=\d+\s+)/gi, ' <ITEM_SEP> ');
            sClean = sClean.replace(/,\s*(?=\d+\s*(?:plates?|servings?|pieces?|pcs?|boxes?|cartons?|packets?|meals?|portions?|trays?|containers?|bowls?|tiffins?|liters?|litres?|kgs?|kilograms?|[a-zA-Z]+))/gi, ' <ITEM_SEP> ');
            sClean = sClean.replace(/\bwith\s+(?=(?:coconut\s+)?chutney|sambar|dal|raita)\b/gi, ' <ITEM_SEP> ');
            sClean = sClean.replace(/\b(?:we have|there are also|there are|i have|we are donating|i want to donate|we want to donate|i would like to donate)\b\s*/gi, '');

            const chunks = sClean.split('<ITEM_SEP>').map(c => c.trim().replace(/^[.,;\s]+|[.,;\s]+$/g, '')).filter(Boolean);

            for (const chunk of chunks) {
                const cTime = parseTimeFromStr(chunk);
                const cStorage = parseStorageFromStr(chunk);

                const itemHours = cTime !== null ? cTime : sTime;
                const itemStorage = cStorage !== null ? cStorage : sStorage;

                // 1. Flexible match for quantity & unit anywhere in chunk (prefix or suffix)
                const qM = chunk.match(/\b(\d+(?:\.\d+)?)\s*(liters?|litres?|kilograms?|kgs?|plates?|servings?|pieces?|pcs?|boxes?|packets?|trays?|containers?|meals?|portions?)?\b/i);
                let qty = 1;
                let unit = 'plates';
                let foodStr = chunk;

                if (qM) {
                    qty = parseFloat(qM[1]);
                    if (qM[2]) {
                        const rawU = qM[2].toLowerCase();
                        if (rawU.includes('litre') || rawU.includes('liter')) unit = 'litres';
                        else if (rawU.includes('kg') || rawU.includes('kilo')) unit = 'kg';
                        else if (rawU.includes('serv')) unit = 'servings';
                        else if (rawU.includes('piec') || rawU.includes('pc')) unit = 'pieces';
                        else if (rawU.includes('box')) unit = 'boxes';
                        else if (rawU.includes('packet')) unit = 'packets';
                        else if (rawU.includes('tray')) unit = 'trays';
                        else if (rawU.includes('container')) unit = 'containers';
                        else unit = 'plates';
                    }
                    foodStr = foodStr.replace(qM[0], '');
                }

                // 2. Clean adjectives and prep times without deleting subsequent dish names
                foodStr = foodStr.replace(/\b(?:cooked|prepared|made)\s+\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b/gi, '');
                foodStr = foodStr.replace(/\b\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b/gi, '');
                foodStr = foodStr.replace(/\b(?:freshly|fresh|cooked|prepared|made|stored|kept|hot|cold|warm|room temperature)\b/gi, '');
                foodStr = foodStr.replace(/\bof\b/gi, '');
                foodStr = foodStr.replace(/^\s*(?:and|also|plus|along with|with|there are|we have|i have|some)\s+/gi, '').trim();
                foodStr = foodStr.replace(/^[.,;\s]+|[.,;\s]+$/g, '').replace(/\s+/g, ' ');

                // Reject stopwords or empty leftovers
                if (!foodStr || foodStr.length < 2 || ['prepared', 'along', 'cooked', 'stored', 'kept', 'and', 'and also', 'along with'].includes(foodStr.toLowerCase())) {
                    continue;
                }

                foodStr = cleanTranscriptDuplicates(foodStr);
                const fLow = foodStr.toLowerCase();
                let matchedName = canonicalNames[fLow];
                if (!matchedName) {
                    for (const [k, v] of Object.entries(canonicalNames)) {
                        if (fLow.includes(k)) {
                            matchedName = v;
                            break;
                        }
                    }
                }
                if (!matchedName) {
                    matchedName = foodStr.split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join(' ');
                }
                if (!uM) {
                    if (/puri|poori|chapati|chapathi|roti|idli|vada|dosa/i.test(foodStr)) {
                        unit = 'pieces';
                    }
                }

                if (!parsedItems.some(it => it.name.toLowerCase() === matchedName.toLowerCase())) {
                    parsedItems.push({
                        name: matchedName,
                        quantity: qty,
                        unit: unit,
                        hours_ago: itemHours,
                        storage_condition: itemStorage
                    });
                }
            }
        }

        if (parsedItems.length > 0) {
            data.items = parsedItems;
            data.food_name = parsedItems[0].name;
            data.quantity = parsedItems[0].quantity;
            data.unit = parsedItems[0].unit;
            data.hours_ago = parsedItems[0].hours_ago;
            data.storage_condition = parsedItems[0].storage_condition;
        }

        return data;
    }


    function highlightField(el) {
        if (!el) return;
        el.classList.add('jivahar-ai-highlighted');
        el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        setTimeout(() => {
            el.classList.remove('jivahar-ai-highlighted');
        }, 3000);
    }

    function applyParsedDataToDonorForm(data) {
        let count = 0;

        // Dynamic Multi-Item Card Generation:
        // Automatically create distinct cards in the food list for ALL items spoken!
        const itemsList = (data.items && Array.isArray(data.items) && data.items.length > 0)
            ? data.items
            : (data.food_name ? [{
                name: data.food_name,
                quantity: data.quantity || 1,
                unit: data.unit || 'plates',
                storage_condition: data.storage_condition || 'Room Temperature',
                prep_time: data.prep_time,
                hours_ago: data.hours_ago || 1.0
            }] : []);

        if (itemsList.length > 0) {
            const freshCards = [];
            const globalHours = (typeof data.hours_ago === 'number' && data.hours_ago >= 0) ? data.hours_ago : null;
            itemsList.forEach((it) => {
                const hasHours = (typeof it.hours_ago === 'number' && it.hours_ago >= 0);
                const effectiveHours = hasHours ? it.hours_ago : globalHours;
                const prepTime = it.prep_time || data.prep_time || (effectiveHours !== null ? formatLocalDateTime(new Date(Date.now() - effectiveHours * 3600 * 1000)) : null);
                const storage = it.storage_condition || data.storage_condition || 'Room Temperature';

                let edibility = null;
                // Only evaluate shelf-life edibility if BOTH prepTime and storage condition are explicitly known!
                if (prepTime && storage) {
                    const diffHours = hasHours ? it.hours_ago : Math.max(0, (Date.now() - new Date(prepTime).getTime()) / (1000 * 60 * 60));
                    let baseShelf = 5.0;
                    if (storage.toLowerCase().includes('refrigerat')) baseShelf = 30.0;
                    else if (storage.toLowerCase().includes('frozen')) baseShelf = 120.0;
                    else if (storage.toLowerCase().includes('hot')) baseShelf = 4.0;
                    const isEdible = diffHours <= baseShelf;
                    const remainingHours = Math.max(0, Math.round((baseShelf - diffHours) * 10) / 10);

                    edibility = {
                        is_edible: isEdible,
                        status: isEdible ? "Edible" : "Not Edible",
                        hours_elapsed: Math.round(diffHours * 10) / 10,
                        shelf_life_hours: baseShelf,
                        remaining_hours: remainingHours,
                        reason: isEdible ? `Safe for donation within ${baseShelf}h safe shelf window (~${remainingHours}h remaining).` : `Exceeded safe shelf limit (${baseShelf}h).`
                    };
                }

                freshCards.push({
                    name: it.name,
                    category: 'Cooked Food',
                    quantity: it.quantity,
                    unit: it.unit,
                    prepDate: prepTime,
                    storageCondition: storage,
                    edibility: edibility,
                    photo: null,
                    packages: 1
                });
                count++;
            });

            // Cleanly replace items in memory & local storage to eliminate ghost/duplicate cards
            if (typeof window.setDonationItems === 'function') {
                window.setDonationItems(freshCards);
            } else {
                if (window.currentDonationItems) {
                    window.currentDonationItems.length = 0;
                    freshCards.forEach(c => window.currentDonationItems.push(c));
                } else {
                    window.currentDonationItems = freshCards;
                }
                if (typeof window.renderFoodItems === 'function') window.renderFoodItems();
                if (typeof window.saveDraft === 'function') window.saveDraft();
            }

            if (typeof window.resetAddFoodItemForm === 'function') window.resetAddFoodItemForm();

            // Collapse manual add form and show 'Add Another Food Item' button
            const formContainer = document.getElementById('add-item-form-container');
            const showBtn = document.getElementById('btn-show-add-form');
            if (formContainer && showBtn) {
                formContainer.style.display = 'none';
                showBtn.style.display = 'flex';
            }
        }

        // Pickup Address
        const addrInput = document.getElementById('input-pickup-address1');
        const searchAddrInput = document.getElementById('donorPickupSearchInput');
        if (data.pickup_address) {
            if (addrInput) {
                addrInput.value = data.pickup_address;
                addrInput.dispatchEvent(new Event('input'));
                highlightField(addrInput);
                count++;
            }
            if (searchAddrInput) {
                searchAddrInput.value = data.pickup_address;
                searchAddrInput.dispatchEvent(new Event('input'));
                if (window.donorPickupPicker && typeof window.donorPickupPicker.searchAddress === 'function') {
                    window.donorPickupPicker.searchAddress(data.pickup_address);
                }
            }
            const summaryAddr = document.getElementById('summary-pickup-address');
            if (summaryAddr) summaryAddr.textContent = data.pickup_address;
        }

        // Contact Name
        const contactNameInput = document.getElementById('input-contact-name');
        if (contactNameInput && (data.contact_name || data.name)) {
            contactNameInput.value = data.contact_name || data.name;
            contactNameInput.dispatchEvent(new Event('input'));
            highlightField(contactNameInput);
            count++;
            const summaryContact = document.getElementById('summary-contact');
            if (summaryContact) summaryContact.textContent = contactNameInput.value;
        }

        // Contact Phone
        const contactPhoneInput = document.getElementById('input-contact-phone');
        if (contactPhoneInput && (data.contact_phone || data.phone)) {
            contactPhoneInput.value = data.contact_phone || data.phone;
            contactPhoneInput.dispatchEvent(new Event('input'));
            highlightField(contactPhoneInput);
            count++;
        }

        // Vehicle Constraints
        const vehicleSelect = document.getElementById('input-vehicle-constraints');
        if (vehicleSelect && data.vehicle_constraints) {
            for (let i = 0; i < vehicleSelect.options.length; i++) {
                if (vehicleSelect.options[i].text.toLowerCase().includes(data.vehicle_constraints.toLowerCase())) {
                    vehicleSelect.selectedIndex = i;
                    vehicleSelect.dispatchEvent(new Event('change'));
                    highlightField(vehicleSelect);
                    count++;
                    break;
                }
            }
        }

        // Special Transport
        if (data.special_transport) {
            const trVal = data.special_transport.toLowerCase() === 'yes' ? 'yes' : 'no';
            const radio = document.querySelector(`input[name="transport"][value="${trVal}"]`);
            if (radio) {
                radio.checked = true;
                radio.dispatchEvent(new Event('change'));
                count++;
            }
        }

        // Notes
        const notesTextarea = document.querySelector('#step-info-content textarea');
        if (notesTextarea && data.notes) {
            notesTextarea.value = data.notes;
            notesTextarea.dispatchEvent(new Event('input'));
            highlightField(notesTextarea);
            count++;
        }

        if (typeof window.saveDraft === 'function') window.saveDraft();
        return count;
    }

    // Initialize Voice Feature on Donor Page
    function initDonorVoiceCard() {
        const toggleBtn = document.getElementById('btn-toggle-voice-card');
        const popupCard = document.getElementById('donor-voice-popup-card');
        const closeBtn = document.getElementById('btn-close-voice-popup');
        const startBtn = document.getElementById('btn-vcard-start-record');
        const stopBtn = document.getElementById('btn-vcard-stop-record');
        const autoFillBtn = document.getElementById('btn-vcard-run-autofill');
        const transcriptArea = document.getElementById('vcard-popup-transcript');
        const statusEl = document.getElementById('vcard-popup-status');

        if (!toggleBtn || !popupCard) return;

        // 1. Toggle Card when clicking Microphone symbol
        toggleBtn.addEventListener('click', (e) => {
            e.preventDefault();
            const isHidden = popupCard.style.display === 'none' || !popupCard.style.display;
            if (isHidden) {
                popupCard.style.display = 'block';
                toggleBtn.classList.add('is-card-open');
                if (transcriptArea) transcriptArea.focus();
            } else {
                popupCard.style.display = 'none';
                toggleBtn.classList.remove('is-card-open');
                if (recognition && isListening) {
                    try { recognition.stop(); } catch(err) {}
                    isListening = false;
                }
            }
        });

        // 2. Close button
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                popupCard.style.display = 'none';
                toggleBtn.classList.remove('is-card-open');
                if (recognition && isListening) {
                    try { recognition.stop(); } catch(err) {}
                    isListening = false;
                }
            });
        }

        // 3. Start Record button
        if (startBtn) {
            startBtn.addEventListener('click', () => {
                if (!recognition) {
                    recognition = initSpeechRecognition(
                        (transcriptText) => {
                            if (transcriptArea) transcriptArea.value = transcriptText;
                        },
                        () => {
                            // On End
                            if (startBtn) {
                                startBtn.disabled = false;
                                startBtn.classList.remove('is-recording');
                                startBtn.innerHTML = '<i class="fa-solid fa-microphone"></i> Start Record';
                            }
                            if (stopBtn) stopBtn.disabled = true;
                        }
                    );
                }

                if (!recognition) {
                    alert("Speech recognition is not supported in this browser. Please type directly into the box.");
                    return;
                }

                finalTranscript = '';
                if (transcriptArea) transcriptArea.value = '';
                try {
                    recognition.start();
                    startBtn.disabled = true;
                    startBtn.classList.add('is-recording');
                    startBtn.innerHTML = '<i class="fa-solid fa-microphone-lines fa-fade"></i> Recording...';
                    if (stopBtn) stopBtn.disabled = false;
                    if (statusEl) {
                        statusEl.innerHTML = '<span style="color:#b91c1c; font-weight:700;">🔴 Listening to your voice... Speak your surplus food & pickup details now.</span>';
                    }
                } catch (e) {
                    console.warn("Recognition start notice:", e);
                }
            });
        }

        // 4. Stop button
        if (stopBtn) {
            stopBtn.addEventListener('click', () => {
                if (recognition && isListening) {
                    try { recognition.stop(); } catch(e) {}
                    isListening = false;
                }
                if (startBtn) {
                    startBtn.disabled = false;
                    startBtn.classList.remove('is-recording');
                    startBtn.innerHTML = '<i class="fa-solid fa-microphone"></i> Start Record';
                }
                stopBtn.disabled = true;
                if (statusEl) {
                    statusEl.innerHTML = 'Speech recorded. Click <strong>Auto Fill</strong> to populate the form.';
                }
            });
        }

        // 5. Auto Fill button (with duplicate listener guard & fast timeout)
        if (autoFillBtn && !autoFillBtn.dataset.voiceBound) {
            autoFillBtn.dataset.voiceBound = 'true';
            autoFillBtn.addEventListener('click', async (e) => {
                e.preventDefault();
                const text = transcriptArea ? transcriptArea.value.trim() : '';
                if (!text) {
                    alert("Please speak or enter your donation details into the box first.");
                    if (transcriptArea) transcriptArea.focus();
                    return;
                }

                // Stop recording if still active
                if (recognition && isListening) {
                    try { recognition.stop(); } catch(err) {}
                    isListening = false;
                    if (startBtn) {
                        startBtn.disabled = false;
                        startBtn.classList.remove('is-recording');
                        startBtn.innerHTML = '<i class="fa-solid fa-microphone"></i> Start Record';
                    }
                    if (stopBtn) stopBtn.disabled = true;
                }

                autoFillBtn.disabled = true;
                autoFillBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Auto-Filling...';
                if (statusEl) {
                    statusEl.innerHTML = '<i class="fa-solid fa-brain fa-fade" style="color:#16a34a;"></i> Analyzing food items...';
                }

                let result = null;

                try {
                    // Fast fetch with AbortController (max 1.5s timeout)
                    for (const ep of candidateEndpoints) {
                        try {
                            const controller = new AbortController();
                            const timer = setTimeout(() => controller.abort(), 1500);
                            const res = await fetch(ep, {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ text: text, context: 'donation' }),
                                signal: controller.signal
                            });
                            clearTimeout(timer);
                            if (res.ok) {
                                const data = await res.json();
                                if (data && data.success && data.data) {
                                    result = data;
                                    break;
                                }
                            }
                        } catch(netErr) {}
                    }

                    // Fallback to client-side NLP parser if server did not respond
                    if (!result || !result.data) {
                        const parsed = clientSideParseVoiceTranscript(text);
                        result = { success: true, data: parsed };
                    }

                    if (result && result.success && result.data) {
                        const count = applyParsedDataToDonorForm(result.data);
                        const itemsCount = (result.data.items && result.data.items.length) || (result.data.food_name ? 1 : count);
                        
                        autoFillBtn.innerHTML = '<i class="fa-solid fa-check"></i> Auto-Filled!';
                        if (statusEl) {
                            statusEl.innerHTML = `<strong>✅ Successfully added ${itemsCount} food item card(s)!</strong>`;
                        }

                        // Smoothly scroll down to the newly created food cards
                        setTimeout(() => {
                            const listEl = document.getElementById('dynamic-food-list');
                            if (listEl) listEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        }, 250);

                        // Auto-minimize popup card after 1.8 seconds so cards are prominent
                        setTimeout(() => {
                            if (popupCard) popupCard.style.display = 'none';
                            if (toggleBtn) toggleBtn.classList.remove('is-card-open');
                            autoFillBtn.innerHTML = '<i class="fa-solid fa-bolt"></i> Auto Fill';
                            autoFillBtn.disabled = false;
                        }, 1800);
                    } else {
                        alert("Could not extract details. Please try speaking again.");
                        autoFillBtn.innerHTML = '<i class="fa-solid fa-bolt"></i> Auto Fill';
                        autoFillBtn.disabled = false;
                    }
                } catch (err) {
                    console.error("Auto Fill error:", err);
                    // Safe client fallback
                    const parsed = clientSideParseVoiceTranscript(text);
                    applyParsedDataToDonorForm(parsed);
                    autoFillBtn.innerHTML = '<i class="fa-solid fa-check"></i> Auto-Filled!';
                    setTimeout(() => {
                        autoFillBtn.innerHTML = '<i class="fa-solid fa-bolt"></i> Auto Fill';
                        autoFillBtn.disabled = false;
                    }, 2000);
                } finally {
                    setTimeout(() => {
                        if (autoFillBtn.disabled) {
                            autoFillBtn.disabled = false;
                            autoFillBtn.innerHTML = '<i class="fa-solid fa-bolt"></i> Auto Fill';
                        }
                    }, 2200);
                }
            });
        }
    }

    // Auto-init on load
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initDonorVoiceCard);
    } else {
        setTimeout(initDonorVoiceCard, 100);
    }

})();
