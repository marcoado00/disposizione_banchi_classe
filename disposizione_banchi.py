import streamlit as st
import random
import pandas as pd

st.set_page_config(page_title="Generatore Disposizione Banchi", page_icon="🏫", layout="wide")

# Titolo
st.title("🏫 Generatore Disposizione Banchi Classe")
st.markdown("---")

# Inizializza session state
if 'layout_generato' not in st.session_state:
    st.session_state.layout_generato = False
if 'seating' not in st.session_state:
    st.session_state.seating = []

# Fase 1: Input parametri
if not st.session_state.layout_generato:
    st.subheader("📝 Inserisci i parametri della classe")

    col1, col2 = st.columns(2)

    with col1:
        num_studenti = st.number_input("Numero totale di studenti", min_value=1, value=25, step=1)
        primafila_input = st.text_input(
            "Numero(i) di registro studenti in prima fila (separati da virgola)",
            placeholder="Es: 3, 7, 12, 18"
        )

    with col2:
        num_file = st.number_input("Numero di colonne", min_value=1, value=5, step=1)
        num_righe = st.number_input("Numero di file", min_value=1, value=5, step=1)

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
            # Crea layout vuoto
            layout = []
            for r in range(num_righe * 2 - 1):
                row = []
                for c in range(num_file * 2 - 1):
                    if r % 2 == 0 and c % 2 == 0:
                        row.append({'type': 'desk', 'value': None})
                    else:
                        row.append({'type': 'space', 'value': None})
                layout.append(row)

            # ASSEGNAZIONE IMMEDIATA
            # Crea lista di tutti i numeri di registro
            tutti_studenti = [str(i) for i in range(1, num_studenti + 1)]

            # Rimuovi gli studenti di prima fila dalla lista generale
            studenti_rimanenti = [s for s in tutti_studenti if s not in primafila_studenti]

            # Shuffle studenti rimanenti
            random.shuffle(studenti_rimanenti)

            # Assegna prima fila: mescola studenti obbligatori
            primafila_shuffled = primafila_studenti.copy()
            random.shuffle(primafila_shuffled)

            # Aggiungi studenti normali per riempire la prima fila
            posti_prima_fila = num_file
            studenti_da_aggiungere = posti_prima_fila - len(primafila_shuffled)

            if studenti_da_aggiungere > 0 and len(studenti_rimanenti) > 0:
                # Prendi studenti dalla lista rimanenti per riempire la prima fila
                extra_prima_fila = studenti_rimanenti[:studenti_da_aggiungere]
                primafila_completa = primafila_shuffled + extra_prima_fila
                random.shuffle(primafila_completa)
                # Rimuovi questi studenti dalla lista rimanenti
                studenti_rimanenti = studenti_rimanenti[studenti_da_aggiungere:]
            else:
                primafila_completa = primafila_shuffled

            # Assegna prima fila
            primafila_index = 0
            for c in range(0, num_file * 2 - 1, 2):
                if primafila_index < len(primafila_completa):
                    layout[0][c]['value'] = primafila_completa[primafila_index]
                    primafila_index += 1
                else:
                    layout[0][c]['value'] = 'V'

            # Assegna altri banchi
            student_index = 0
            for r in range(2, num_righe * 2 - 1, 2):
                for c in range(0, num_file * 2 - 1, 2):
                    if student_index < len(studenti_rimanenti):
                        layout[r][c]['value'] = studenti_rimanenti[student_index]
                        student_index += 1
                    else:
                        layout[r][c]['value'] = 'V'

            st.session_state.seating = layout
            st.session_state.num_studenti = num_studenti
            st.session_state.primafila_studenti = primafila_studenti
            st.session_state.num_file = num_file
            st.session_state.num_righe = num_righe
            st.session_state.layout_generato = True
            st.rerun()

# Fase 2: Mostra layout e assegna posti
else:
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        if st.button("🎲 Assegna Posti Randomicamente", type="primary", use_container_width=True):
            num_studenti = st.session_state.num_studenti
            primafila_studenti = st.session_state.primafila_studenti
            num_file = st.session_state.num_file
            num_righe = st.session_state.num_righe

            # Verifica ancora
            if len(primafila_studenti) > num_file:
                st.error(
                    f"❌ Errore: ci sono {len(primafila_studenti)} studenti da mettere in prima fila ma solo {num_file} banchi disponibili in prima fila")
            else:
                # Crea lista di tutti i numeri di registro
                tutti_studenti = [str(i) for i in range(1, num_studenti + 1)]

                # Rimuovi gli studenti di prima fila dalla lista generale
                studenti_rimanenti = [s for s in tutti_studenti if s not in primafila_studenti]

                # Shuffle studenti rimanenti
                random.shuffle(studenti_rimanenti)

                # Copia layout
                new_layout = [row[:] for row in st.session_state.seating]

                # Assegna prima fila: mescola studenti obbligatori
                primafila_shuffled = primafila_studenti.copy()
                random.shuffle(primafila_shuffled)

                # Aggiungi studenti normali per riempire la prima fila
                posti_prima_fila = num_file
                studenti_da_aggiungere = posti_prima_fila - len(primafila_shuffled)

                if studenti_da_aggiungere > 0 and len(studenti_rimanenti) > 0:
                    # Prendi studenti dalla lista rimanenti per riempire la prima fila
                    extra_prima_fila = studenti_rimanenti[:studenti_da_aggiungere]
                    primafila_completa = primafila_shuffled + extra_prima_fila
                    random.shuffle(primafila_completa)
                    # Rimuovi questi studenti dalla lista rimanenti
                    studenti_rimanenti = studenti_rimanenti[studenti_da_aggiungere:]
                else:
                    primafila_completa = primafila_shuffled

                # Assegna prima fila
                primafila_index = 0
                for c in range(0, num_file * 2 - 1, 2):
                    if primafila_index < len(primafila_completa):
                        new_layout[0][c]['value'] = primafila_completa[primafila_index]
                        primafila_index += 1
                    else:
                        new_layout[0][c]['value'] = 'V'

                # Assegna altri banchi
                student_index = 0
                for r in range(2, num_righe * 2 - 1, 2):
                    for c in range(0, num_file * 2 - 1, 2):
                        if student_index < len(studenti_rimanenti):
                            new_layout[r][c]['value'] = studenti_rimanenti[student_index]
                            student_index += 1
                        else:
                            new_layout[r][c]['value'] = 'V'

                st.session_state.seating = new_layout
                st.rerun()

    with col2:
        if st.button("🔄 Ricomincia", use_container_width=True):
            st.session_state.layout_generato = False
            st.session_state.seating = []
            st.rerun()

    st.markdown("---")

    # Mostra layout aula
    st.subheader("🎯 Disposizione Aula")

    # Crea la visualizzazione dell'aula (invertita - dall'ultima riga alla prima)
    html_output = "<div style='display: flex; justify-content: center;'><div>"

    # Inverti l'ordine delle righe per mostrare la prima fila in basso
    for r in reversed(range(len(st.session_state.seating))):
        row = st.session_state.seating[r]
        html_output += "<div style='display: flex; gap: 5px; margin-bottom: 5px;'>"
        for c, cell in enumerate(row):
            if cell['type'] == 'desk':
                value = cell['value'] if cell['value'] else '▢'

                # Colore blu solo per studenti obbligatori in prima fila
                is_special = value in st.session_state.primafila_studenti if hasattr(st.session_state,
                                                                                     'primafila_studenti') else False

                if is_special and value != 'V' and value != '▢':
                    bg_color = '#dbeafe'
                    border_color = '#3b82f6'
                elif value and value != 'V' and value != '▢':
                    bg_color = '#dcfce7'
                    border_color = '#22c55e'
                else:
                    bg_color = '#f3f4f6'
                    border_color = '#9ca3af'

                # Banco vuoto
                if value == 'V':
                    bg_color = '#fef3c7'
                    border_color = '#f59e0b'

                html_output += f"""
                    <div style='width: 50px; height: 50px; 
                                background-color: {bg_color}; 
                                border: 2px solid {border_color}; 
                                border-radius: 6px; 
                                display: flex; 
                                align-items: center; 
                                justify-content: center; 
                                font-weight: bold; 
                                font-size: 16px;
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                        {value}
                    </div>
                """
            else:
                html_output += "<div style='width: 50px; height: 50px;'></div>"
        html_output += "</div>"

    html_output += "</div></div>"

    st.markdown(html_output, unsafe_allow_html=True)

    # Lavagna in basso
    st.markdown("""
        <div style='background-color: #fef3c7; border: 3px solid #f59e0b; 
                    padding: 15px; text-align: center; border-radius: 10px; 
                    font-weight: bold; font-size: 20px; margin-top: 30px;'>
            📋 LAVAGNA
        </div>
    """, unsafe_allow_html=True)

    # Legenda
    st.markdown("---")
    st.markdown("### 📖 Legenda:")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("🔵 **Blu** = Studenti con obbligo prima fila")
    with col2:
        st.markdown("🟢 **Verde** = Studenti senza obbligo di prima fila")
    with col3:
        st.markdown("🟡 **Giallo (V)** = Banco vuoto")
