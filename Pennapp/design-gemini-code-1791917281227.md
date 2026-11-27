# DESIGN.md — PennApp Design System

## 1. Overview

* **Prodotto:** PennApp — Web app e-commerce mobile-first per la selezione e l'acquisto online di articoli enogastronomici.
* **Scopo:** Offrire un'esperienza d'acquisto digitale fluida, raffinata e immersiva per vini, formaggi, salumi e specialità artigianali.
* **Pubblico Target:** Appassionati di cibo e vino gourmet, estimatori di prodotti tipici e acquirenti di fascia medio-alta.
* **Piattaforme:** Web Responsive (Mobile-first, Tablet, Desktop).

### Principi di Design
1. **Densità Elegante e Funzionale:** Struttura compatta basata su griglia a 8px per mostrare un'ampia selezione di articoli riducendo lo scrolling, senza mai compromettere la leggibilità o il respiro visivo.
2. **Calore Artigianale Tradizionale:** Palette cromatica ricca (Bordeaux e Azzurro Scuro) unita a fondi caldi crema e ombre morbide ad effetto rilievo, per evocare l'atmosfera di una bottega d'eccellenza.
3. **Gerarchia Dinamica e Guidata:** Uso distinto dei colori d'azione (Bordeaux per conversioni, Azzurro Scuro per struttura/filtri) e della tipografia (Serif d'impatto per i titoli, Sans-serif pulito per la UI).
4. **Accessibilità ed Usabilità Mobile-First:** Bersagli di tocco minimi di `44x44px`, anelli di focus visibili a contrasto elevato e piena conformità agli standard WCAG 2.1 AA.

---

## 2. Brand & Personalità

* **Aggettivi di Brand:** Gourmet, Rustico Caldo, Artigianale, Elegante, Dinamico.
* **Atmosfera Visiva:** Un'esperienza visiva sofisticata ma accogliente, ispirata alle cantine storiche e alle gastronomie di lusso reinterprete in chiave e-commerce moderna.
* **Riferimenti di Ispirazione:** E-commerce vinicoli d'eccellenza, carte dei vini di alta ristorazione, mercati enogastronomici artigianali.
* **Anti-Pattern Visivi (Da evitare):**
  * Layout piatti, freddi o minimalisti-futuristici in stile tech.
  * Colori ipersaturi, tonalità neon o sfondi grigi metallici.
  * Estetica "hard-discount" con badge promozionali invasivi o disordinati.
  * Uso di font Serif decorativi nel corpo del testo o nell'interfaccia di navigazione.

---

## 3. Color System

### Main Tokens Table
| Token | HEX | Ruolo | Regola d'Uso |
| :--- | :--- | :--- | :--- |
| `--color-primary` | `#5C1D24` | Bordeaux | Pulsanti primari (CTA), prezzi in evidenza, logo, stati attivi nav |
| `--color-primary-hover` | `#45151B` | Bordeaux Scuro | Stato hover e active dei pulsanti primari |
| `--color-secondary` | `#1D3557` | Azzurro Scuro | Header secondari, filtri attivi, pulsanti secondari, focus ring |
| `--color-secondary-hover`| `#14253E` | Azzurro Scuro Profondo | Hover sui componenti secondari |
| `--color-accent` | `#C68B59` | Legno Caldo / Ambra | Dettagli d'accento, icone in evidenza, selezioni speciali |
| `--color-bg-base` | `#FFFFFF` | Bianco Puro | Sfondo di card, modali, container e menu a comparsa |
| `--color-bg-warm` | `#F8F5F0` | Crema / Legno Chiaro | Sfondo generale dell'applicazione e delle sezioni alternato |
| `--color-border` | `#E2D9CD` | Bordo Caldo Neutro | Divisori, bordi di card, input e contenitori |

### Neutri (Scale 50-900)
| Token | HEX | Uso |
| :--- | :--- | :--- |
| `--color-neutral-50` | `#FAF8F5` | Sfondi ultralight e stati hover leggeri |
| `--color-neutral-100` | `#F8F5F0` | Sfondo applicazione generale e aree di riposo |
| `--color-neutral-200` | `#E2D9CD` | Bordi di default e divisori strutturali |
| `--color-neutral-300` | `#C8BCAC` | Bordi di hover, stati disabilitati |
| `--color-neutral-500` | `#8C7E72` | Testo secondario disattivato, placeholder input |
| `--color-neutral-700` | `#4A3F35` | Testo secondario, etichette e metadati |
| `--color-neutral-900` | `#1A1512` | Testo primario principale per titoli e corpo |

### Colori Semantici
| Token | HEX | Uso |
| :--- | :--- | :--- |
| `--color-success` | `#2D6A4F` | Disponibilità prodotto, successo aggiunta carrello |
| `--color-warning` | `#D97706` | Scorte in esaurimento, avvisi d'ordine |
| `--color-error` | `#B91C1C` | Errori nei form, prodotti esauriti |
| `--color-info` | `#1D3557` | Informazioni di spedizione e certificazioni (DOCG, DOP, IGP) |

### Surface & Text Mapping
* **Light Mode (Default):** Surface: `#FFFFFF` / `#F8F5F0` | Text Primary: `#1A1512` | Text Secondary: `#4A3F35`
* **Dark Mode:** Disattivata (Il brand mantiene una palette calda e luminosa in stile bottega).

### Coppie di Contrasto (WCAG AA)
* **Testo Primario (`#1A1512`) su Sfondo Crema (`#F8F5F0`):** Ratio 15.2:1 (Superato ✅)
* **Pulsante Bordeaux (`#5C1D24`) con Testo Bianco (`#FFFFFF`):** Ratio 9.8:1 (Superato ✅)
* **Pulsante Azzurro Scuro (`#1D3557`) con Testo Bianco (`#FFFFFF`):** Ratio 11.5:1 (Superato ✅)

---

## 4. Typography

* **Font Title/Heading:** `Bodoni MT`, `Bodoni 72`, `Didot`, serif[cite: 1].
* **Font Body/UI:** `Source Sans Pro`, `Inter`, -apple-system, sans-serif[cite: 1].

### Typography Scale Table
| Token | Size (rem/px) | Weight | Line-Height | Letter-Spacing | Uso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--font-display` | 2.25rem / 36px | Bold (700) | 1.2 | -0.02em | Hero title, banner promozionali |
| `--font-h1` | 1.75rem / 28px | Bold (700) | 1.25 | -0.01em | Titoli principali di pagina |
| `--font-h2` | 1.375rem / 22px | SemiBold (600) | 1.3 | 0.00em | Titoli sezioni, nomi categoria |
| `--font-h3` | 1.125rem / 18px | SemiBold (600) | 1.35 | 0.00em | Nomi prodotti su card |
| `--font-body-lg` | 1.00rem / 16px | Regular (400) | 1.5 | 0.00em | Descrizioni estese e articoli |
| `--font-body` | 0.875rem / 14px | Regular (400) | 1.45 | 0.01em | Testo principale UI, input, etichette |
| `--font-caption` | 0.75rem / 12px | Medium (500) | 1.4 | 0.02em | Badge, denominazioni (DOCG/DOP), metadati |

### Regole Tipografiche
* **Titoli:** Usare sempre `Bodoni MT` per `display`, `h1`, `h2` e `h3`.
* **Corpo e UI:** Usare sempre `Source Sans Pro` / `Inter` per testi legali, opzioni form, bottoni e prezzi.
* **Cifre e Prezzi:** Renderizzare i prezzi sempre in Sans-serif bold (es. **28,50 €**) per la massima chiarezza visiva.

---

## 5. Spacing & Layout

* **Unità Base:** `8px` (con sottomultiplo a `4px` per interfacce compatte).
* **Densità:** Elevata / Compatta per consentire la visualizzazione rapida di più articoli su schermo.

### Scale Spacing Table
| Token | Valore (px) | Valore (rem) | Uso Tipico |
| :--- | :--- | :--- | :--- |
| `--space-1` | 4px | 0.25rem | Spaziatura interna badge, padding compatti |
| `--space-2` | 8px | 0.5rem | Gap tra icona e testo, spaziature tra elementi compatti |
| `--space-3` | 12px | 0.75rem | Padding interno di card veloci, gap griglia mobile |
| `--space-4` | 16px | 1.0rem | Padding standard di moduli, card e input |
| `--space-6` | 24px | 1.5rem | Spaziatura tra sezioni correlate |
| `--space-8` | 32px | 2.0rem | Margini superiori ed inferiori tra blocchi di pagina |

### Breakpoints & Grid Table
| Breakpoint | Range Larghezza | Colonne | Gutter | Margine Esterno | Max-Width Container |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mobile** | `< 768px` | 4 | 12px | 12px | 100% |
| **Tablet** | `768px - 1023px` | 8 | 16px | 24px | 100% |
| **Desktop**| `≥ 1024px` | 12 | 20px | 32px | 1280px |

---

## 6. Shape & Elevation

### Border Radius
| Token | Valore | Uso |
| :--- | :--- | :--- |
| `--radius-sm` | 4px | Contatori quantità, etichette sottili |
| `--radius-md` | 8px | Product Card, campi input, immagini, pulsanti |
| `--radius-lg` | 12px | Modali, Drawer, Banner promozionali |
| `--radius-pill` | 9999px | Badge denominazioni (DOCG/DOP), pillole filtri |

### Spessori Bordo
* `--border-thin`: `1px solid var(--color-border)` (Default per card e input)
* `--border-thick`: `2px solid var(--color-secondary)` (Stato focus ed elementi attivi)

### Ombre ed Elevazioni (Warm Shadows)
```css
/* Elevazione sm: Card prodotto standard in stato di riposo */
--shadow-sm: 0px 2px 4px rgba(74, 63, 53, 0.06);

/* Elevazione md: Card al passaggio del mouse, Dropdown */
--shadow-md: 0px 6px 12px -2px rgba(74, 63, 53, 0.10);

/* Elevazione lg: Mini-carrello floating, Bottom Navigation, Modali */
--shadow-lg: 0px 12px 24px -4px rgba(74, 63, 53, 0.15);