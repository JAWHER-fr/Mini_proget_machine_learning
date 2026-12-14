"""
Générateur du rapport final universitaire (RAPPORT_FINAL.pdf) à partir des données
réelles enregistrées dans results/metrics/ et results/figures/.
"""

import json
from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = ROOT_DIR / "results" / "figures"
METRICS_DIR = ROOT_DIR / "results" / "metrics"
PDF_PATH = ROOT_DIR / "RAPPORT_FINAL.pdf"


def register_unicode_fonts() -> tuple[str, str, str]:
    """Enregistre DejaVu (inclus dans Matplotlib) pour un support UTF-8 complet."""
    mpl_ttf_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    regular_ttf = mpl_ttf_dir / "DejaVuSans.ttf"
    bold_ttf = mpl_ttf_dir / "DejaVuSans-Bold.ttf"
    mono_ttf = mpl_ttf_dir / "DejaVuSansMono.ttf"

    if regular_ttf.exists() and bold_ttf.exists():
        pdfmetrics.registerFont(TTFont("DejaVu", str(regular_ttf)))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(bold_ttf)))
        if mono_ttf.exists():
            pdfmetrics.registerFont(TTFont("DejaVuMono", str(mono_ttf)))
            return "DejaVu", "DejaVu-Bold", "DejaVuMono"
        return "DejaVu", "DejaVu-Bold", "DejaVu"
    return "Helvetica", "Helvetica-Bold", "Courier"


def add_page_number(canvas, doc):
    """Ajoute un pied de page avec le nom de l'étudiant et le numéro de page."""
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont("DejaVu", 8.5)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(
        2 * cm,
        1.2 * cm,
        "ISI Kef — L3 Groupe C • Jawher DRIDI • Mini-Projet Machine Learning (2025-2026)",
    )
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def make_table(
    data: list[list],
    col_widths=None,
    font_name: str = "DejaVu",
    bold_font: str = "DejaVu-Bold",
    font_size: float = 8.2,
) -> Table:
    """Construit un tableau stylisé avec retour à la ligne automatique."""
    header_cell_style = ParagraphStyle(
        "TblHeader",
        fontName=bold_font,
        fontSize=font_size,
        leading=font_size + 2.5,
        textColor=colors.white,
        alignment=TA_LEFT,
    )
    body_cell_style = ParagraphStyle(
        "TblBody",
        fontName=font_name,
        fontSize=font_size,
        leading=font_size + 2.5,
        textColor=colors.HexColor("#1e293b"),
        alignment=TA_LEFT,
    )
    wrapped_data = []
    for r_idx, row in enumerate(data):
        style = header_cell_style if r_idx == 0 else body_cell_style
        wrapped_data.append(
            [cell if isinstance(cell, Paragraph) else Paragraph(str(cell), style) for cell in row]
        )

    table = Table(wrapped_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def scaled_image(img_path: Path, max_width_cm: float = 16.5, max_height_cm: float = 10.5) -> Image:
    """Charge une image en conservant ses proportions."""
    img = Image(str(img_path))
    iw, ih = img.imageWidth, img.imageHeight
    max_w = max_width_cm * cm
    max_h = max_height_cm * cm
    ratio = min(max_w / iw, max_h / ih)
    img.drawWidth = iw * ratio
    img.drawHeight = ih * ratio
    img.hAlign = "CENTER"
    return img


def generate_pdf() -> Path:
    """Génère RAPPORT_FINAL.pdf à la racine du projet."""
    font_reg, font_bold, font_mono = register_unicode_fonts()

    with open(METRICS_DIR / "eda_summary.json", "r", encoding="utf-8") as f:
        eda = json.load(f)
    with open(METRICS_DIR / "evaluation_metrics.json", "r", encoding="utf-8") as f:
        tr = json.load(f)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontName=font_bold,
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#0f172a"),
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    subtitle_style = ParagraphStyle(
        "DocSub",
        parent=styles["Normal"],
        fontName=font_reg,
        fontSize=11.5,
        leading=16,
        textColor=colors.HexColor("#1e3a8a"),
        alignment=TA_CENTER,
        spaceAfter=18,
    )
    h1_style = ParagraphStyle(
        "H1Custom",
        parent=styles["Heading1"],
        fontName=font_bold,
        fontSize=13.5,
        leading=17,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=10,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "H2Custom",
        parent=styles["Heading2"],
        fontName=font_bold,
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=8,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["Normal"],
        fontName=font_reg,
        fontSize=9.4,
        leading=13.4,
        textColor=colors.HexColor("#1e293b"),
        alignment=TA_JUSTIFY,
        spaceAfter=5.5,
    )
    caption_style = ParagraphStyle(
        "CaptionCustom",
        parent=styles["Normal"],
        fontName=font_reg,
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#475569"),
        alignment=TA_CENTER,
        spaceBefore=3,
        spaceAfter=9,
    )
    code_style = ParagraphStyle(
        "CodeCustom",
        parent=styles["Normal"],
        fontName=font_mono,
        fontSize=8.0,
        leading=11.2,
        textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f1f5f9"),
        leftIndent=8,
        rightIndent=8,
        spaceBefore=4,
        spaceAfter=8,
    )

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.9 * cm,
        title="Mini-Projet Machine Learning — Prédiction Auto MPG",
        author="Jawher DRIDI — Filière L3 Groupe C — ISI Kef",
    )

    story = []

    # ==================== PAGE DE GARDE ====================
    header_data = [
        [
            Paragraph(
                "<b>Institut Supérieur d'Informatique du Kef</b><br/>Département d'Informatique",
                ParagraphStyle("hc", fontName=font_reg, fontSize=9.5, alignment=TA_CENTER),
            ),
            Paragraph(
                "<b>Filière : L3 — Groupe C</b><br/>Année Universitaire : 2025-2026",
                ParagraphStyle("hc2", fontName=font_reg, fontSize=9.5, alignment=TA_CENTER),
            ),
        ]
    ]
    header_tbl = Table(header_data, colWidths=[9.5 * cm, 7.5 * cm])
    header_tbl.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#1e3a8a")),
                ("INNERGRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#94a3b8")),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(header_tbl)
    story.append(Spacer(1, 3.0 * cm))

    story.append(
        Paragraph(
            "Matière : Machine Learning<br/>Enseignante : Mme Raouia BOUABDALLAH<br/><br/>"
            "<b>Réalisé par : Jawher DRIDI (L3 — Groupe C)</b>",
            ParagraphStyle(
                "ens",
                fontName=font_reg,
                fontSize=11,
                leading=16,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#334155"),
            ),
        )
    )
    story.append(Spacer(1, 1.2 * cm))
    story.append(Paragraph("Rapport de Mini-Projet Machine Learning", title_style))
    story.append(
        Paragraph(
            "Construction, Évaluation et Déploiement d'un Modèle de Prédiction<br/>"
            "avec API Flask et Application Web Interactive<br/><br/>"
            "<i>Thème : Prédiction de la consommation automobile (Auto MPG)</i>",
            subtitle_style,
        )
    )
    story.append(Spacer(1, 2.2 * cm))

    summary_box = [
        ["Paramètre du projet", "Détail"],
        ["Jeu de données", "Auto MPG (398 véhicules, 9 variables)"],
        ["Tâche", "Régression supervisée (prédiction de mpg)"],
        ["Modèle retenu", tr["best_model_name"]],
        [
            "Performances (Test)",
            f"R² = {tr['best_model_metrics']['R2']:.4f} | RMSE = {tr['best_model_metrics']['RMSE']:.4f} | MAE = {tr['best_model_metrics']['MAE']:.4f}",
        ],
        ["Stack technique", "Python, Pandas, NumPy, Seaborn, Scikit-learn, Joblib, Flask, HTML/CSS/JS"],
    ]
    story.append(make_table(summary_box, col_widths=[5.2 * cm, 11.8 * cm], font_name=font_reg, bold_font=font_bold))
    story.append(PageBreak())

    # ==================== 1. INTRODUCTION ====================
    story.append(Paragraph("1. Introduction et objectif du projet", h1_style))
    story.append(
        Paragraph(
            "Dans le cadre du module <b>Machine Learning</b> (Filière L3, ISI Kef), ce mini-projet a pour "
            "objectif de concevoir une chaîne complète d'apprentissage automatique de bout en bout : "
            "de l'analyse exploratoire des données (EDA) et du prétraitement jusqu'au déploiement d'un modèle "
            "entraîné sous forme d'API REST Flask consommée par une application web responsive.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "Nous avons retenu une problématique concrète de <b>régression supervisée</b> : prédire la "
            "consommation de carburant d'un véhicule en <b>MPG (Miles Per Gallon)</b> à partir de ses "
            "caractéristiques mécaniques et techniques (cylindres, cylindrée, puissance, poids, accélération, "
            "année du modèle et origine géographique). Ce problème est idéal pour comparer des modèles linéaires "
            "et non linéaires, analyser le graphique résiduel exigé dans le sujet et offrir une démonstration "
            "claire avec conversion automatique en L/100 km.",
            body_style,
        )
    )

    # ==================== 2. DESCRIPTION DU JEU DE DONNÉES ====================
    story.append(Paragraph("2. Description du jeu de données", h1_style))
    story.append(Paragraph("2.1 Structure, types de variables et valeurs manquantes", h2_style))
    story.append(
        Paragraph(
            f"Le jeu de données <b>Auto MPG</b> contient <b>{eda['n_rows']} observations</b> et "
            f"<b>{eda['n_cols']} variables</b>, sans aucun doublon exact ({eda['duplicates']} doublons). "
            "L'audit de qualité identifie <b>6 valeurs manquantes</b> uniquement dans la colonne "
            "<i>horsepower</i> (soit <b>1,51 %</b> des données), traitées proprement par imputation médiane.",
            body_style,
        )
    )

    var_rows = [
        ["Variable", "Type", "Manquantes", "Rôle et description"],
        ["mpg", "float64 (Continue)", "0", "Variable cible : consommation en Miles Per Gallon"],
        ["cylinders", "int64 (Discrète)", "0", "Nombre de cylindres du moteur (3 à 8)"],
        ["displacement", "float64 (Continue)", "0", "Cylindrée du moteur en cubic inches (68 à 455)"],
        ["horsepower", "float64 (Continue)", "6 (1,51%)", "Puissance du moteur en chevaux (46 à 230)"],
        ["weight", "int64 (Continue)", "0", "Poids du véhicule en livres / lbs (1613 à 5140)"],
        ["acceleration", "float64 (Continue)", "0", "Temps d'accélération 0–60 mph en secondes (8,0 à 24,8)"],
        ["model_year", "int64 (Discrète)", "0", "Année du modèle (70 à 82 pour 1970–1982)"],
        ["origin", "str (Catégorielle)", "0", "Origine : usa (249), japan (79), europe (70)"],
        ["name", "str (Texte)", "0", "Nom commercial du véhicule (exclu de la modélisation)"],
    ]
    story.append(make_table(var_rows, col_widths=[2.9 * cm, 3.4 * cm, 2.5 * cm, 8.2 * cm], font_name=font_reg, bold_font=font_bold))
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph("2.2 Analyse exploratoire visuelle et corrélations", h2_style))
    story.append(
        Paragraph(
            f"La variable cible <i>mpg</i> a une moyenne de <b>{eda['describe']['mpg']['mean']:.2f}</b> "
            f"(écart-type = {eda['describe']['mpg']['std']:.2f}, médiane = {eda['describe']['mpg']['50%']:.2f}) "
            "et varie de 9,0 à 46,6 mpg. La matrice de corrélation montre de fortes corrélations négatives "
            "avec le poids (<b>r = -0,83</b>), la cylindrée (<b>r = -0,80</b>), la puissance (<b>r = -0,78</b>) "
            "et les cylindres (<b>r = -0,78</b>). Les corrélations positives avec <i>model_year</i> (<b>r = +0,58</b>) "
            "et <i>acceleration</i> (<b>r = +0,42</b>) reflètent l'amélioration de la sobriété des moteurs entre 1970 et 1982.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Choix des variables pertinentes :</b> les 7 caractéristiques techniques (<i>cylinders, displacement, "
            "horsepower, weight, acceleration, model_year, origin</i>) sont conservées. La colonne <i>name</i> "
            "(identifiant textuel presque unique) est exclue pour éviter tout surapprentissage.",
            body_style,
        )
    )

    story.append(scaled_image(FIGURES_DIR / "01_distribution_mpg.png", 16.0, 6.2))
    story.append(Paragraph("Figure 1 : Distribution et boîte à moustaches de la variable cible (mpg).", caption_style))

    story.append(scaled_image(FIGURES_DIR / "02_correlation_heatmap.png", 13.0, 8.5))
    story.append(Paragraph("Figure 2 : Matrice de corrélation de Pearson entre variables numériques.", caption_style))

    story.append(scaled_image(FIGURES_DIR / "03_relations_bivariees.png", 16.0, 10.2))
    story.append(Paragraph("Figure 3 : Relations bivariées clés (mise en évidence de la courbure non linéaire).", caption_style))

    story.append(scaled_image(FIGURES_DIR / "04_variables_categorielles.png", 16.0, 6.4))
    story.append(Paragraph("Figure 4 : Consommation (mpg) selon l'origine et le nombre de cylindres.", caption_style))
    story.append(PageBreak())

    # ==================== 3. MODÉLISATION ====================
    story.append(Paragraph("3. Modélisation et justification du modèle choisi", h1_style))
    story.append(Paragraph("3.1 Prétraitement anti-fuite et séparation Train / Test", h2_style))
    story.append(
        Paragraph(
            f"Le jeu de données est séparé en <b>{tr['train_size']} observations d'apprentissage (80 %)</b> et "
            f"<b>{tr['test_size']} observations de test (20 %)</b> (<code>random_state=42</code>). Pour éviter toute "
            "fuite de données (<i>data leakage</i>), toutes les étapes de préparation sont encapsulées dans un "
            "<code>ColumnTransformer</code> ajusté uniquement sur l'apprentissage : imputation médiane pour "
            "<i>horsepower</i>, standardisation (<code>StandardScaler</code>) et encodage <code>OneHotEncoder(drop='first')</code>.",
            body_style,
        )
    )

    story.append(Paragraph("3.2 Comparaison des algorithmes et justification du modèle", h2_style))
    comp_rows = [["Modèle", "CV R² (5-fold)", "CV RMSE", "MAE (Test)", "MSE (Test)", "RMSE (Test)", "R² (Test)"]]
    for row in tr["model_comparison"]:
        comp_rows.append(
            [
                row["model"],
                f"{row['CV_R2_mean']:.4f}",
                f"{row['CV_RMSE_mean']:.4f}",
                f"{row['MAE']:.4f}",
                f"{row['MSE']:.4f}",
                f"{row['RMSE']:.4f}",
                f"{row['R2']:.4f}",
            ]
        )
    story.append(
        make_table(
            comp_rows,
            col_widths=[4.8 * cm, 2.0 * cm, 1.9 * cm, 2.0 * cm, 2.0 * cm, 2.1 * cm, 2.2 * cm],
            font_name=font_reg,
            bold_font=font_bold,
            font_size=7.8,
        )
    )
    story.append(Spacer(1, 0.25 * cm))

    story.append(
        Paragraph(
            "<b>Justification du modèle choisi :</b> la <b>Régression Polynomiale (degré 2 avec régularisation Ridge, "
            "α = 5,0)</b> obtient le meilleur score en validation croisée (<b>CV R² = 0,8614</b>, <b>CV RMSE = 2,9191</b>) "
            "et surpasse nettement la régression linéaire simple (R² test : 0,8449 → 0,9052). Ce gain s'explique par "
            "la courbure observée en Figure 3 : les termes quadratiques et d'interaction capturent l'effet non linéaire "
            "du poids et de la puissance tout en restant contrôlés contre le surapprentissage grâce à la pénalisation Ridge L2.",
            body_style,
        )
    )

    story.append(Paragraph("3.3 Paramètres obtenus et interprétation", h2_style))
    top_coefs = tr["polynomial_ridge_params"]["top_10_coefficients"][:6]
    coef_rows = [["Terme (variables standardisées)", "Coefficient Ridge", "Interprétation physique"]]
    interpretations = {
        "num__weight": "Effet dominant : un poids élevé réduit fortement le mpg",
        "num__model_year": "Progrès technologique : les modèles récents consomment moins",
        "num__horsepower": "Une puissance moteur élevée accroît la consommation",
        "num__acceleration cat__origin_usa": "Interaction spécifique aux véhicules américains",
        "num__displacement": "Une cylindrée importante diminue l'efficacité",
        "num__displacement num__model_year": "Interaction traduisant l'optimisation des moteurs récents",
    }
    for item in top_coefs:
        feat = item["feature"]
        coef_rows.append([feat, f"{item['coef']:+.4f}", interpretations.get(feat, "Effet quadratique / d'interaction")])
    story.append(make_table(coef_rows, col_widths=[5.8 * cm, 2.7 * cm, 8.5 * cm], font_name=font_reg, bold_font=font_bold, font_size=8.0))

    # ==================== 4. ÉVALUATION ET RÉSIDUS ====================
    story.append(Paragraph("4. Évaluation du modèle et interprétation des résultats", h1_style))
    bm = tr["best_model_metrics"]
    rs = tr["residual_stats"]
    story.append(
        Paragraph(
            f"Sur le jeu de test (80 véhicules jamais vus durant l'entraînement), le modèle atteint "
            f"<b>MAE = {bm['MAE']:.4f} mpg</b>, <b>MSE = {bm['MSE']:.4f}</b>, <b>RMSE = {bm['RMSE']:.4f} mpg</b> "
            f"et <b>R² = {bm['R2']:.4f}</b> (90,52 % de variance expliquée). Par rapport à la régression linéaire "
            "simple (RMSE = 2,8877), l'erreur RMSE diminue de plus de <b>21,8 %</b>.",
            body_style,
        )
    )

    story.append(scaled_image(FIGURES_DIR / "06_comparaison_modeles.png", 16.2, 6.2))
    story.append(Paragraph("Figure 5 : Comparaison des performances (RMSE et R²) des 5 modèles évalués.", caption_style))

    story.append(scaled_image(FIGURES_DIR / "07_graphique_residuel.png", 16.2, 6.2))
    story.append(Paragraph("Figure 6 : Graphique résiduel (y_réel - y_prédit vs y_prédit) et distribution des résidus.", caption_style))

    story.append(
        Paragraph(
            f"<b>Interprétation du graphique résiduel :</b> les résidus sont centrés autour de zéro "
            f"(<b>moyenne = {rs['mean']:.4f} mpg</b>, écart-type = {rs['std']:.4f} mpg) et se répartissent de façon "
            "homogène entre -4 et +4 mpg sur la quasi-totalité des véhicules. Limite identifiée : quelques écarts "
            "négatifs isolés apparaissent pour les très hauts mpg (min = -8,48 mpg autour de 39 mpg prédits), "
            "traduisant un nombre plus restreint de véhicules ultra-économes dans les données d'époque (1970–1982).",
            body_style,
        )
    )

    story.append(
        KeepTogether(
            [
                scaled_image(FIGURES_DIR / "08_reel_vs_predit.png", 9.6, 6.8),
                Paragraph("Figure 7 : Nuage des valeurs réelles versus valeurs prédites sur le jeu de test.", caption_style),
            ]
        )
    )
    story.append(PageBreak())

    # ==================== 5. DÉPLOIEMENT API & WEB ====================
    story.append(Paragraph("5. Déploiement du modèle (API Flask + application web)", h1_style))
    story.append(Paragraph("5.1 Architecture complète du système et communication Frontend–API", h2_style))
    story.append(
        Paragraph(
            "Le système suit une architecture client-serveur claire en trois couches : "
            "(1) le <b>frontend</b> (<code>frontend/index.html</code>, <code>style.css</code>, <code>script.js</code>) "
            "collecte et valide les caractéristiques saisies puis envoie une requête HTTP <code>POST /predict</code> au "
            "format JSON via l'API <code>fetch()</code> ; (2) l'<b>API REST Flask</b> (<code>api/app.py</code>) valide "
            "strictement les types et bornes, convertit le JSON en DataFrame Pandas et appelle le modèle chargé ; "
            "(3) le <b>pipeline Scikit-learn</b> (<code>model/trained_model.joblib</code>) applique automatiquement "
            "l'imputation, la standardisation, l'encodage One-Hot et la régression polynomiale avant de renvoyer le "
            "résultat (MPG, L/100 km et classe énergétique).",
            body_style,
        )
    )

    api_rows = [
        ["Endpoint", "Méthode", "Rôle"],
        ["/", "GET", "Sert l'interface web interactive (HTML/CSS/JS)"],
        ["/health", "GET", "Retourne l'état du service et les métriques du modèle"],
        ["/model-info", "GET", "Fournit les bornes de validation et le benchmark"],
        ["/predict", "POST", "Valide le JSON reçu et retourne la prédiction réelle du modèle"],
    ]
    story.append(make_table(api_rows, col_widths=[3.0 * cm, 2.2 * cm, 11.8 * cm], font_name=font_reg, bold_font=font_bold))
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph("5.2 Tests de l'API et résultats vérifiés depuis le frontend", h2_style))
    story.append(
        Paragraph(
            'curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" '
            '-d \'{"cylinders":4,"displacement":97,"horsepower":75,"weight":2150,"acceleration":16.5,"model_year":81,"origin":"japan"}\'<br/>'
            'Réponse (200 OK) → {"predicted_mpg": 35.06, "liters_per_100km": 6.71, "efficiency_class": "Économique"}',
            code_style,
        )
    )
    story.append(
        Paragraph(
            "Les <b>7 tests automatisés</b> (<code>tests/test_api.py</code>) et les tests en direct depuis le "
            "navigateur web confirment le fonctionnement complet : chargement réel du modèle <code>.joblib</code>, "
            "gestion des valeurs nulles sur <i>horsepower</i>, rejet HTTP 400 sur données invalides et affichage dynamique :",
            body_style,
        )
    )
    demo_rows = [
        ["Profil testé", "Caractéristiques principales", "MPG prédit", "L / 100 km", "Classe"],
        ["Citadine Japonaise", "4 cyl., 75 ch, 2150 lbs, 1981", "35,06 mpg", "6,71 L", "Économique"],
        ["Berline Européenne", "4 cyl., 98 ch, 2670 lbs, 1979", "26,86 mpg", "8,76 L", "Modérée"],
        ["Muscle Car USA", "8 cyl., 165 ch, 4200 lbs, 1971", "14,35 mpg", "16,39 L", "Élevée"],
    ]
    story.append(make_table(demo_rows, col_widths=[3.6 * cm, 5.4 * cm, 2.6 * cm, 2.5 * cm, 2.9 * cm], font_name=font_reg, bold_font=font_bold))

    # ==================== 6. CONCLUSION ====================
    story.append(Paragraph("6. Conclusion et pistes d'amélioration", h1_style))
    story.append(
        Paragraph(
            "Ce mini-projet a permis de couvrir l'intégralité du cycle de vie d'un modèle de Machine Learning : "
            "analyse exploratoire Seaborn, prétraitement sans fuite de données, comparaison objective de cinq "
            "algorithmes, validation par métriques de régression et analyse des résidus, puis déploiement complet "
            "via une API Flask et une application web ergonomique.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Pistes d'amélioration :</b> (1) enrichir le jeu de données avec des véhicules modernes (hybrides, "
            "turbocompressés, électriques) ; (2) optimiser les hyperparamètres du modèle Random Forest ou Gradient "
            "Boosting (qui atteint déjà R² = 0,9142 sur le test) ; (3) conteneuriser l'application avec Docker et "
            "ajouter une spécification OpenAPI/Swagger.",
            body_style,
        )
    )

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Rapport PDF généré : {PDF_PATH}")
    return PDF_PATH


if __name__ == "__main__":
    generate_pdf()
