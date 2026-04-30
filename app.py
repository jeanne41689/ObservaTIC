import streamlit as st
import pandas as pd
import os
import json
import plotly.express as px

st.set_page_config(page_title="ObservaTIC", layout="wide")

params=st.query_params

if st.session_state.get('auth'): 
    admin_id=st.session_state['user_id']
elif "form" in params:
    admin_id=params.get("form").lower()
else:
    admin_id="general"

fichier_csv= f"donnees_{admin_id}.csv"

def gérer_comptes(nouveau_compte=None):
    fichier_users = "utilisateurs.json"
    if not os.path.exists(fichier_users):
        with open(fichier_users, "w") as f:
            json.dump({"admin": "admin2026"}, f)
            
    with open(fichier_users, "r") as f:
        comptes = json.load(f)
        
    if nouveau_compte:
        comptes.update(nouveau_compte)
        with open(fichier_users, "w") as f:
            json.dump(comptes, f)
    return comptes


st.markdown("""
    <style>
    /* Fond de l'application */
    .stApp{
            background-color: #00BFFF;
    }
            
    [data-testid="stSidebar"]{
            background-color: white !important;
    }
    /* Titres principaux en noir */
    h1, h2, h3,p,span {
        color: black !important;
    }

    /* Style du bouton (vert par défaut) */
    div.stButton > button:first-child {
        background-color: #4B5320; 
        color: white !important;
        border: None;
        border-radius:5px;
        padding: 0.5rem 1rem;
        transition: background-color 0.3s ease !important;
    }

    /* Style du bouton au survol */
    div.stButton > button:first-child:hover {
        background-color: #218838; 
        color: white !important;
    }

    /* Style du bouton quand on clique (actif) */
    div.stButton > button:first-child:active {
        background-color: #dc3545 !important; 
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

def sauvegarder_donnees(nouvelles_donnees, nom_fichier):
    df = pd.DataFrame([nouvelles_donnees])
    if os.path.exists(nom_fichier):
        df.to_csv(nom_fichier, mode='a', header=False, index=False)
    else:
        df.to_csv(nom_fichier, mode='w', header=True, index=False)

st.sidebar.title("Navigation")
mode_acces = st.sidebar.selectbox("Accès", ["Se connecter", "Créer un compte"])

st.sidebar.info(f"Espace de travail actif : **{admin_id.capitalize()}**")
if mode_acces == "Créer un compte":
    choix="Formulaire de Collecte"
    st.sidebar.subheader("Inscription")
    with st.sidebar.form("form_inscription"):
        new_user = st.text_input("Choisir un identifiant unique")
        new_pwd = st.text_input("Choisir un mot de passe", type="password")
        submit_reg = st.form_submit_button("S'inscrire")
        if submit_reg:
            comptes_existants = gérer_comptes()
            if new_user in comptes_existants:
                st.error("Cet identifiant est déjà utilisé. Veuillez en choisir un autre.")
            elif new_user == "" or new_pwd == "":
                st.warning(" Veuillez remplir tous les champs.")
            else:
                gérer_comptes({new_user: new_pwd})
                st.success("Compte créé ! Connectez-vous avec votre identifiant.")

elif mode_acces == "Se connecter":
    st.sidebar.subheader("Connexion")
    choix = "Espace Administrateur"
else:
    choix= st.sidebar.radio("Aller vers :", ["Formulaire de Collecte", "Espace Administrateur"])

if choix=="Formulaire de Collecte":
    st.header("Formulaire de Collecte")
    st.write("Saisissez les informations recueillies auprès des établissements scolaires.")

    
    with st.form("formulaire_tic"):
        st.subheader("Informations sur l'établissement et Accessibilité")
        col1, col2 = st.columns(2)
        with col1:
            nom_etablissement = st.text_input("Nom de l'établissement*")
            nb_eleves = st.number_input("Nombre total d'élèves", min_value=0)
            ville = st.text_input("Ville/Localité")
            statut = st.selectbox("Statut", ["Public", "Privé"])
            nb_enseignants= st.number_input("Nombre total d'enseignants", min_value=0, step=1)
        with col2:
            type_etab = st.selectbox("Type d'établissement", ["Lycée", "Collège", "ENIEG"])
            region = st.selectbox("Région",["Extrême-Nord","Nord","Adamaoua","Nord-Ouest","Sud-Ouest","Ouest","Littoral","Centre","Sud","Est"])
            arrondissement= st.text_input("Arrondissement")
            internet = st.radio("Connexion Internet fonctionnelle ?", ["Oui", "Non", "Partielle"])
            disciplines_tic= st.multiselect("Matières intégrant les TIC",["Informatique","Mathématiques","Sciences","Langues","Autres"])

        st.divider()
        st.subheader("Equipements et Maintenance")
        
        c1, c2 = st.columns(2)
        with c1:
            ordinateurs = st.number_input("Nombre d'ordinateurs pour élèves", min_value=0)
            fonctionnels= st.number_input("Nombre d'appareils fonctionnels", min_value=0)
            pc_enseignants= st.number_input("PC dédiés aux enseignants",min_value=0, step=1)
            energie= st.selectbox("Source d'energie",["Secteur (ENEO)","Solaire","Groupe Electrogène","Aucune"])
        with c2:
            salles_info = st.number_input("Nombre de salles multimédia", min_value=0)
            annee_acquisition= st.number_input("Année moyenne d'acquisition",min_value=2000,max_value=2026, step=1)
            frequence_coupure= st.selectbox("Fréquences des coupures",["Rares","Hebdomadaires","Quotidiennes"])
            budget_maintenance= st.number_input("Budget maintenance annuel(FCFA estimé)", min_value=0)
        

        observations = st.text_area("Observations particulères(état du matériel, électricité, etc.)")
        
        
        bouton_sauvegarder = st.form_submit_button("Enregistrer")
        
        if bouton_sauvegarder:
            if not nom_etablissement or not ville:
                st.error("Erreur: Le nom et la ville sont obligatoires.")
            else:
                nouvelle_donnee = {
                "Etablissement": nom_etablissement,
                "Type": type_etab,
                "Région": region,
                "Ville": ville,
                "Arrondissement": arrondissement,
                "Statut": statut,
                "Eleves": nb_eleves,
                "Internet": internet,
                "Nombre total d'enseignants formés": nb_enseignants,
                "Matière intégrant les TIC": ",".join(disciplines_tic),
                "Total_PC": ordinateurs,
                "Salles": salles_info,
                "Ordinateurs fonctionnels": fonctionnels,
                "PC_enseignants": pc_enseignants,
                "Année d'acquisition": annee_acquisition,
                "Source d'énergie": energie,
                "Fréquences des coupures": frequence_coupure,
                "Budget": budget_maintenance,
                "Observations": observations
            }
            
                sauvegarder_donnees(nouvelle_donnee, fichier_csv)
                st.success(f"Les données pour {nom_etablissement} ont été enregistrées avec succès dans l'espace {admin_id}!")


elif choix=="Espace Administrateur":
    st.title("Panneau d'Administration")
    st.write(f"Gestion de la base de données;**{fichier_csv}**")
    with st.form("connexion_admin"):
        input_user = st.text_input("Identifiant")
        input_mdp = st.text_input("Mot de passe", type="password")
        bouton_entrer = st.form_submit_button("Entrer")
        
    if bouton_entrer:
        comptes = gérer_comptes()
        if input_user in comptes and input_mdp == comptes[input_user]:
            st.session_state['auth'] = True
            st.session_state['user_id'] = input_user
        else:
            st.error("Identifiant ou mot de passe incorrect")

    if st.session_state.get('auth'):
        fichier_perso = f"donnees_{st.session_state['user_id']}.csv"
        
        onglet_dash, onglet_gestion= st.tabs(["Tableau de Bord","Gestion des Données"])
        with onglet_gestion:
                st.header(" Réinitialiser les données")
                admin_id= st.session_state.get('user_id', 'general')
    
                url_public = f"https://24g2903-mbenda-njoundje-annaelle-christina.streamlit.app/?form={admin_id}"
    
                st.info("Copiez ce lien et envoyez-le aux établissements pour collecter des données directement dans votre base :")
                st.code(url_public) 
    
                st.divider()
                
                st.divider()
                st.error("Zone de danger")
                if st.button("Réinitialiser cette base de données"):
                    os.remove(fichier_csv)
                    st.rerun() 
    
        if os.path.exists(fichier_csv):
            df = pd.read_csv(fichier_csv)

            with onglet_dash:
                st.header("Analyse Descriptive")

                if not df.empty:
        
                    taux_fonct = (df['Ordinateurs fonctionnels'].sum() / df['Total_PC'].sum() * 100) if df['Total_PC'].sum() > 0 else 0
        
                    ratio_eleve_pc = (df['Eleves'].sum() / df['Ordinateurs fonctionnels'].sum()) if df['Ordinateurs fonctionnels'].sum() > 0 else 0
        
                    taux_internet = (df[df['Internet'] == 'Oui'].shape[0] / df.shape[0] * 100) if df.shape[0] > 0 else 0

                    m1, m2, m3 = st.columns(3)
                    cible_fonc=80.0
                    delta_fonc=taux_fonct-cible_fonc
                    m1.metric(label="Taux de Fonctionnalité", value=f"{taux_fonct:.1f}%", delta=f"{delta_fonc:.1f}% vs Cible (80%)",delta_color="normal")
                    norme_ratio=20.0
                    delta_ratio=ratio_eleve_pc-norme_ratio
                    m2.metric(label="Ratio Élève / PC", value=f"{ratio_eleve_pc:.1f}", delta=f"{delta_ratio:.1f} vs Norme (20)", delta_color="inverse")
                    delta_internet= taux_internet-100.0
                    m3.metric(label="Accès Internet Complet", value=f"{taux_internet:.1f}%", delta=f"{delta_internet:.1f}% vs Objectif", delta_color="normal")

                    st.divider()

                    col_g1, col_g2 = st.columns(2)
        
                    with col_g1:
                        st.subheader("Répartition par Type d'Établissement")
                        df_repartition=df.groupby('Type')['Total_PC'].sum().reset_index()
                        fig_type = px.pie(df_repartition, values='Total_PC', names='Type', hole=0.4 , color_discrete_sequence=px.colors.qualitative.Pastel, labels={'Total_PC':'Total des PC'})
                        fig_type.update_traces(textinfo='percent+label', hoverinfo='label+value', pull=[0.05, 0, 0])
                        fig_type.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
                        st.plotly_chart(fig_type, use_container_width=True)

                    with col_g2:
                        st.subheader("État de maintenance par Région")
                        df['En panne']= df['Total_PC']-df['Ordinateurs fonctionnels']
                        df_reg_stacked=df.groupby('Région')[['Ordinateurs fonctionnels', 'En panne']].sum().reset_index()
                        fig_reg = px.bar(df_reg_stacked, x='Région', y=['Ordinateurs fonctionnels', 'En panne'],labels={'value':'Nombre de PC','variable': 'Etat'}, color_discrete_map= {'Ordinateurs fonctionnels':'#2ecc71', 'En panne':'#e74c3c'})
                        fig_reg.update_layout(barmode='stack')
                        st.plotly_chart(fig_reg, use_container_width=True)

                    st.subheader("Impact de la stabilité électrique sur le matériel")
                    df['taux_fonc_individuel']=(df['Ordinateurs fonctionnels']/df['Total_PC'])*100
                    df['taux_fonc_individuel']=df['taux_fonc_individuel'].fillna(0)
                    df_elec=df.groupby('Fréquences des coupures')['taux_fonc_individuel'].mean().reset_index()
                    ordre_coupures=['Rares','Hebdomadaires','Quotidiennes']
                    df_elec['Fréquences des coupures']=pd.Categorical(df_elec['Fréquences des coupures'], categories=ordre_coupures, ordered=True)
                    df_elec=df_elec.sort_values('Fréquences des coupures')
                    fig_elec=px.bar(df_elec, x='Fréquences des coupures', y='taux_fonc_individuel', color='taux_fonc_individuel', color_continuous_scale='RdYlGn', labels={'taux_fonc_individuel': 'Taux de Fonctionnalité Moyen (%)'}, text_auto='.1f')
                    fig_elec.update_layout(yaxis_range=[0, 100], xaxis_title="Fréquence des coupures d'électricité", coloraxis_showscale=False)
                    st.plotly_chart(fig_elec, use_container_width=True)
                    st.info("**Analyse:** Ce graphique permet de vérifier si les coupures fréquentes de courant (impactant les alimentations et les disques durs) réduisent le taux de matériel opérationnel dans les établissements.")
            
                    st.subheader("Données brutes")
                    st.dataframe(df)
                else:
                    st.info("Le fichier existe mais, il est vide.")
            
        else:
            st.warning(f"Aucune donnée n'a encore été collectée pour l'espace '{admin_id}'. La base est vide.")
            
