import streamlit as st
import random
from desk_editor import desk_editor

st.set_page_config(page_title="Generatore Disposizione Banchi", page_icon="🏫", layout="wide")

# Titolo
st.title("🏫 Generatore Disposizione Banchi Classe")
st.markdown("---")

# Inizializza session state
if 'layout_generato' not in st.session_state:
    st.session_state.layout_generato = False
if 'desks' not in st.session_state:
    st.session_state.desks = []


def genera_assegnazione(desks, num_studenti, primafila_studenti):
    """
    Assegna studenti ai banchi in modo casuale.
    Mantiene le posizioni dei banchi, cambia solo le etichette.
    Gli studenti obbligatori in prima fila vanno ai banchi con is_front_row=True.
    """
    # Conta banchi front_row e non
    front_desks = [d for d in desks if d['is_front_row']]
    other_desks = [d for d in desks if not d['is_front_row']]

    # Crea lista studenti
    tutti_studenti = [str(i) for i in range(1, num_studenti + 1)]
    studenti_rimanenti = [s for s in tutti_studenti if s not in primafila_studenti]
    random.shuffle(studenti_rimanenti)

    # Prepara prima fila
    primafila_shuffled = primafila_studenti.copy()
    random.shuffle(primafila_shuffled)

    # Riempi i banchi di prima fila
    posti_prima_fila = len(front_desks)
    studenti_da_aggiungere = posti_prima_fila - len(primafila_shuffled)

    if studenti_da_aggiungere > 0 and len(studenti_rimanenti) > 0:
        extra = studenti_rimanenti[:studenti_da_aggiungere]
        primafila_completa = primafila_shuffled + extra
        random.shuffle(primafila_completa)
        studenti_rimanenti = studenti_rimanenti[studenti_da_aggiungere:]
    else:
        primafila_completa = primafila_shuffled

    # Assegna etichette ai banchi di prima fila
    for i, desk in enumerate(front_desks):
        if i < len(primafila_completa):
            desk['label'] = primafila_completa[i]
            desk['color_type'] = 'front_row'
        else:
            desk['label'] = 'V'
            desk['color_type'] = 'empty'

    # Assegna etichette agli altri banchi
    for i, desk in enumerate(other_desks):
        if i < len(studenti_rimanenti):
            desk['label'] = studenti_rimanenti[i]
            desk['color_type'] = 'normal'
        else:
            desk['label'] = 'V'
            desk['color_type'] = 'empty'

    return desks


# Fase 1: Input parametri
if not st.session_state.layout_generato:
    st.subheader("📝 Inserisci i parametri della classe")

    col1, col2 = st.columns(2)

    with col1:
        num_studenti = st.number_input("Numero totale di studenti", min_value=1, value=25, step=1)
        primafila_input = st.text_input(
            "Numeri di registro studenti in prima fila (separati da virgola)",
            placeholder="Es: 3, 7, 12, 18"
        )

    with col2:
        num_file = st.number_input("Numero di file (colonne)", min_value=1, value=5, step=1)
        num_righe = st.number_input("Numero di righe", min_value=1, value=5, step=1)

    if st.button("▶️ Genera Layout Aula", type="primary", use_container_width=True):
        # Parse prima fila
        if primafila_input.strip():
            primafila_studenti = [s.strip() for s in primafila_input.split(',') if s.strip()]
        else:
            primafila_studenti = []

        # Validazione
        if len(primafila_studenti) > num_file:
            st.error(
                f"❌ Errore: ci sono {len(primafila_studenti)} studenti da mettere in prima fila ma solo {num_file} banchi disponibili in prima fila")
        else:
            # Genera posizioni iniziali dei banchi come griglia
            # Usiamo percentuali (5% - 95%) con margini per evitare overflow
            desks = []
            desk_id = 0
            margin = 8  # margine percentuale dai bordi
            usable_w = 100 - 2 * margin
            usable_h = 80 - margin  # lascia spazio per la lavagna in basso

            for r in range(num_righe):
                for c in range(num_file):
                    x_pct = margin + (c / max(num_file - 1, 1)) * usable_w if num_file > 1 else 50
                    # y invertita: riga 0 (prima fila) va in basso (y alto), ultima riga va in alto (y basso)
                    y_pct = margin + ((num_righe - 1 - r) / max(num_righe - 1, 1)) * usable_h if num_righe > 1 else 40
                    is_front_row = (r == 0)  # riga 0 = prima fila (vicina alla lavagna)

                    desks.append({
                        'id': desk_id,
                        'x_pct': round(x_pct, 2),
                        'y_pct': round(y_pct, 2),
                        'label': '',
                        'color_type': 'normal',
                        'is_front_row': is_front_row
                    })
                    desk_id += 1

            # Assegna studenti
            desks = genera_assegnazione(desks, num_studenti, primafila_studenti)

            st.session_state.desks = desks
            st.session_state.num_studenti = num_studenti
            st.session_state.primafila_studenti = primafila_studenti
            st.session_state.num_file = num_file
            st.session_state.num_righe = num_righe
            st.session_state.layout_generato = True
            st.rerun()

# Fase 2: Mostra layout interattivo
else:
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        if st.button("🎲 Assegna Posti Randomicamente", type="primary", use_container_width=True):
            # Ri-randomizza solo le etichette, mantieni le posizioni
            st.session_state.desks = genera_assegnazione(
                st.session_state.desks,
                st.session_state.num_studenti,
                st.session_state.primafila_studenti
            )
            st.rerun()

    with col2:
        if st.button("🔄 Ricomincia", use_container_width=True):
            st.session_state.layout_generato = False
            st.session_state.desks = []
            st.rerun()

    st.markdown("---")
    st.subheader("🎯 Disposizione Aula")

    # Calcola altezza canvas in base al numero di righe
    canvas_h = max(400, st.session_state.num_righe * 90 + 80)

    # Mostra il componente drag-and-drop
    updated_positions = desk_editor(
        desks=st.session_state.desks,
        canvas_height=canvas_h,
        key="desk_layout"
    )

    # Se il componente restituisce posizioni aggiornate, salvale
    if updated_positions is not None:
        for pos in updated_positions:
            for desk in st.session_state.desks:
                if desk['id'] == pos['id']:
                    desk['x_pct'] = pos['x_pct']
                    desk['y_pct'] = pos['y_pct']
                    break