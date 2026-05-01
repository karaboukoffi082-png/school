#!/usr/bin/env python
"""Create remaining test data - robust version."""
import os, sys, django, random
from datetime import date, timedelta
from django.db import models
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_school.settings')
sys.path.insert(0, '/home/z/my-project/smart-school-erp')
django.setup()

from django.contrib.auth import get_user_model
from school_classes.models import Classe, Inscription
from subjects.models import Matiere, Affectation
from timetable.models import CreneauHoraire, EmploiDuTemps
from attendance.models import PresenceEleve, PresenceEnseignant
from grades.models import TypeEvaluation, Evaluation, Note
from exams.models import Examen, PlanExamen
from bulletins.models import TypeBulletin, Bulletin, DetailBulletin
from finance.models import TypeFrais, Frais, Paiement
from library_app.models import Livre, Emprunt
from discipline.models import TypeSanction, Sanction
from activities.models import TypeActivite, Activite, Participation
from communication.models import TypeNotification, Notification, MessageContact
from documents.models import TypeDocument, Document

User = get_user_model()

def get_fields(model):
    return [f.name for f in model._meta.get_fields()]

def try_create(model, data, label=""):
    try:
        return model.objects.create(**data)
    except Exception as e:
        print(f"  ! {label}: {str(e)[:60]}")
        return None

def try_get_or_create(model, lookup, defaults, label=""):
    try:
        return model.objects.get_or_create(**lookup, defaults=defaults)
    except Exception as e:
        # print(f"  ! {label}: {str(e)[:60]}")
        try:
            return model.objects.filter(**lookup).first(), False
        except:
            return None, False

print("=== CRÉATION DONNÉES RESTANTES (ROBUSTE) ===")

students = [(i.eleve, i.classe) for i in Inscription.objects.filter(statut="actif").select_related('eleve','classe')]
enseignants = list(User.objects.filter(role="enseignant"))
matieres = list(Matiere.objects.all())
classes = list(Classe.objects.all())
today = date.today()
te_fields = get_fields(TypeEvaluation)
use_code = 'code' in te_fields

# ═══ 8. NOTES ═══
print("\n[8] Notes...")
if use_code:
    for c, n, coef in [("DV1","Devoir 1",1),("DV2","Devoir 2",1),("COMP1","Composition 1",2)]:
        try_get_or_create(TypeEvaluation, {"code":c}, {"nom":n,"coefficient":coef}, f"TE {c}")
else:
    for n, coef in [("Devoir 1",1),("Devoir 2",1),("Composition 1",2)]:
        try_get_or_create(TypeEvaluation, {"nom":n}, {"coefficient":coef}, f"TE {n}")

cnt = 0
for u, cls in students:
    affs = Affectation.objects.filter(classe=cls, annee_scolaire="2025-2026")[:5]
    for aff in affs:
        te_filter = {"code":"DV1"} if use_code else {"nom":"Devoir 1"}
        te = TypeEvaluation.objects.filter(**te_filter).first()
        if not te: continue
        ed = today - timedelta(days=random.randint(10,120))
        try:
            ev, _ = Evaluation.objects.get_or_create(
                matiere=aff.matiere, classe=cls, type_evaluation=te, date_evaluation=ed,
                defaults={"enseignant": aff.enseignant, "trimestre": 1, "annee_scolaire": "2025-2026"})
            Note.objects.get_or_create(evaluation=ev, eleve=u,
                defaults={"note": round(random.uniform(5,20),2), "appreciation": random.choice(["Bien","Assez bien","Insuffisant","Très bien","Excellent"])})
            cnt += 1
        except: pass
print(f"   ✓ {cnt} notes créées")

# ═══ 10. BULLETINS ═══
print("\n[10] Bulletins...")
tb_fields = get_fields(TypeBulletin)
tb_lookup = {"code":"TRIM1"} if 'code' in tb_fields else {"nom":"Bulletin 1er Trimestre"}
tb, _ = try_get_or_create(TypeBulletin, tb_lookup, {"nom":"Bulletin 1er Trimestre"}, "TB")
if not tb: tb = TypeBulletin.objects.first()
cnt = 0
for u, cls in students:
    notes = Note.objects.filter(eleve=u, evaluation__trimestre=1)
    if not notes.exists(): continue
    moy = round(notes.aggregate(avg=models.Avg('note'))['avg'] or 0, 2)
    mention = "Excellent" if moy>=16 else "Très Bien" if moy>=14 else "Bien" if moy>=12 else "Assez Bien" if moy>=10 else "Insuffisant"
    b_data = {"eleve":u,"classe":cls,"type_bulletin":tb,"annee_scolaire":"2025-2026","trimestre":1,"moyenne_generale":moy,"rang":random.randint(1,30),"mention":mention,"appreciation_generale":"Bon travail","effectif_classe":cls.effectif,"date_emission":date(2025,12,20),"statut":"valide"}
    # Filter valid fields
    b_fields = get_fields(Bulletin)
    b_data = {k:v for k,v in b_data.items() if k in b_fields}
    try:
        b, created = Bulletin.objects.get_or_create(eleve=u, classe=cls, type_bulletin=tb, annee_scolaire="2025-2026", defaults=b_data)
        if created:
            for n in notes[:5]:
                db_fields = get_fields(DetailBulletin)
                db_data = {k:v for k,v in {"bulletin":b,"matiere":n.evaluation.matiere,"note":n.note,"coefficient":n.evaluation.type_evaluation.coefficient,"appreciation":n.appreciation}.items() if k in db_fields}
                try: DetailBulletin.objects.get_or_create(bulletin=b, matiere=n.evaluation.matiere, defaults={k:v for k,v in db_data.items() if k not in ['bulletin','matiere']})
                except: pass
        cnt += 1
    except: pass
print(f"   ✓ {Bulletin.objects.count()} bulletins")

# ═══ 11. FINANCE ═══
print("\n[11] Finance...")
tf_fields = get_fields(TypeFrais)
for fn, fm in [("Frais inscription",25000),("Scolarité 1er trim",75000),("Scolarité 2ème trim",75000),("Frais examen",10000)]:
    try_get_or_create(TypeFrais, {"nom":fn}, {"montant":fm}, f"TF {fn}")

cnt = 0
for u, cls in students:
    tf = TypeFrais.objects.first()
    if not tf: break
    fr_fields = get_fields(Frais)
    try:
        fr_data = {k:v for k,v in {"eleve":u,"type_frais":tf,"annee_scolaire":"2025-2026","montant":tf.montant,"statut":"complet","date_echeance":date(2025,9,15)}.items() if k in fr_fields}
        fr, _ = Frais.objects.get_or_create(eleve=u, type_frais=tf, annee_scolaire="2025-2026", defaults={k:v for k,v in fr_data.items() if k not in ['eleve','type_frais','annee_scolaire']})
        pay_fields = get_fields(Paiement)
        pay_data = {k:v for k,v in {"frais":fr,"montant_paye":tf.montant,"date_paiement":date(2025,9,1),"mode_paiement":"especes","statut":"complet","reference":f"PAY-{1000+cnt}"}.items() if k in pay_fields}
        try:
            Paiement.objects.get_or_create(frais=fr, defaults={k:v for k,v in pay_data.items() if k != 'frais'})
            cnt += 1
        except: pass
    except: pass
print(f"   ✓ {Paiement.objects.count()} paiements")

# ═══ 12. BIBLIOTHÈQUE ═══
print("\n[12] Bibliothèque...")
for t,a,ib,nb in [("Maths 4ème","Hachette","978-2-01-123456-0",15),("PC 3ème","Nathan","978-2-09-123456-7",12),("Français 5ème","Magnard","978-2-210-123456-4",20),("HG 4ème","Belin","978-2-701-123456-1",10),("Anglais 3ème","Hatier","978-2-218-123456-8",18),("Le Petit Prince","Saint-Exupéry","978-2-07-061275-8",8)]:
    lv_fields = get_fields(Livre)
    lv_data = {k:v for k,v in {"titre":t,"auteur":a,"nb_exemplaires":nb,"nb_exemplaires_disponibles":nb,"categorie":"Manuel","langue":"Français"}.items() if k in lv_fields}
    try_get_or_create(Livre, {"isbn":ib}, lv_data, f"Livre {t}")
for u, _ in students[:15]:
    lv = random.choice(list(Livre.objects.all()))
    ed = today - timedelta(days=random.randint(5,60))
    emp_fields = get_fields(Emprunt)
    emp_data = {k:v for k,v in {"livre":lv,"emprunteur":u,"date_emprunt":ed,"date_retour_prevue":ed+timedelta(days=14),"date_retour_reelle":ed+timedelta(days=10),"statut":"retourne"}.items() if k in emp_fields}
    try_create(Emprunt, emp_data, f"Emprunt {u.username}")
print(f"   ✓ {Livre.objects.count()} livres, {Emprunt.objects.count()} emprunts")

# ═══ 13. DISCIPLINE ═══
print("\n[13] Discipline...")
ts_fields = get_fields(TypeSanction)
for sn,sg in [("Avertissement oral","leger"),("Avertissement écrit","moyen"),("Blâme","grave"),("Heures de colle","moyen")]:
    ts_data = {k:v for k,v in {"gravite":sg}.items() if k in ts_fields}
    try_get_or_create(TypeSanction, {"nom":sn}, ts_data, f"TS {sn}")
for u, _ in random.sample(students, min(12, len(students))):
    ts = random.choice(list(TypeSanction.objects.all()))
    san_fields = get_fields(Sanction)
    san_data = {k:v for k,v in {"eleve":u,"type_sanction":ts,"date_sanction":today-timedelta(days=random.randint(1,60)),"motif":random.choice(["Retard","Travail non fait","Indiscipline"]),"statut":"actif"}.items() if k in san_fields}
    try_create(Sanction, san_data, f"Sanction {u.username}")
print(f"   ✓ {Sanction.objects.count()} sanctions")

# ═══ 14. ACTIVITÉS ═══
print("\n[14] Activités...")
ta_fields = get_fields(TypeActivite)
for tc,tn in [("SPORT","Sport"),("CULTURE","Culture"),("SORTIE","Sortie"),("CLUB","Club"),("CONCOURS","Concours")]:
    ta_data = {k:v for k,v in {"nom":tn}.items() if k in ta_fields}
    try_get_or_create(TypeActivite, {"code":tc}, ta_data, f"TA {tc}")
for at,tc,ad,lie,st in [("Interclasses Football","SPORT",date(2026,3,15),"Terrain","planifie"),("Portes Ouvertes","CULTURE",date(2026,2,20),"Lycée","planifie"),("Sortie Musée","SORTIE",date(2026,1,25),"Musée","termine")]:
    ta = TypeActivite.objects.filter(code=tc).first()
    if not ta: continue
    act_fields = get_fields(Activite)
    org = User.objects.filter(username="surveillant").first()
    act_data = {k:v for k,v in {"titre":at,"type_activite":ta,"date_debut":ad,"date_fin":ad,"lieu":lie,"statut":st,"description":at,"organisateur":org}.items() if k in act_fields}
    act = try_create(Activite, act_data, f"Act {at}")
    if act:
        for u2, _ in random.sample(students, min(10, len(students))):
            try: Participation.objects.get_or_create(activite=act, eleve=u2, defaults={"statut":"present" if st=="termine" else "inscrit"})
            except: pass
print(f"   ✓ {Activite.objects.count()} activités")

# ═══ 15. COMMUNICATION & DOCUMENTS ═══
print("\n[15] Communication et documents...")
tn_fields = get_fields(TypeNotification)
for tc,tn in [("GENERAL","Général"),("PAIEMENT","Paiement"),("EVALUATION","Évaluation")]:
    try_get_or_create(TypeNotification, {"code":tc}, {"nom":tn}, f"TN {tc}")
for nt,nc,tc in [("Réunion parents","Réunion le 15 mai 2026.","GENERAL"),("Rappel paiement","Régler les frais.","PAIEMENT"),("Résultats compositions","Résultats 1er trimestre.","EVALUATION"),("Conseil de classe","Le 20 décembre.","EVALUATION")]:
    t = TypeNotification.objects.filter(code=tc).first()
    if not t: continue
    notif_fields = get_fields(Notification)
    notif_data = {k:v for k,v in {"titre":nt,"contenu":nc,"type_notification":t,"date_notification":today-timedelta(days=random.randint(1,30)),"statut":"lu","destinataire":"tous"}.items() if k in notif_fields}
    try_create(Notification, notif_data, f"Notif {nt}")
for u, _ in students[:5]:
    org = User.objects.filter(username="directeur").first()
    if org:
        try: MessageContact.objects.create(expediteur=org, destinataire=u, sujet="Bienvenue", contenu="Bienvenue au Lycée !", date_message=date(2025,9,1), statut="lu")
        except: pass
for td,tn in [("CERT_SCOL","Certificat scolarité"),("REL_NOTES","Relevé notes"),("ATTEST","Attestation")]:
    try_get_or_create(TypeDocument, {"code":td}, {"nom":tn}, f"TD {td}")
for u, cls in students[:10]:
    td = TypeDocument.objects.filter(code="CERT_SCOL").first()
    if td:
        try: Document.objects.create(eleve=u, type_document=td, titre=f"Certificat - {u.first_name} {u.last_name}", description=f"Année 2025-2026, {cls.nom}", date_document=today, statut="valide")
        except: pass
print(f"   ✓ {Notification.objects.count()} notifications, {Document.objects.count()} documents")

print("\n" + "="*50)
print("✅ DONNÉES FINALES:")
print(f"  Utilisateurs: {User.objects.count()}")
print(f"  Classes: {Classe.objects.count()} | Inscriptions: {Inscription.objects.count()}")
print(f"  Notes: {Note.objects.count()} | Bulletins: {Bulletin.objects.count()}")
print(f"  Paiements: {Paiement.objects.count()}")
print(f"  Livres: {Livre.objects.count()} | Sanctions: {Sanction.objects.count()}")
print(f"  Activités: {Activite.objects.count()} | Notifications: {Notification.objects.count()}")
print(f"  Documents: {Document.objects.count()}")
print(f"  Présences: {PresenceEleve.objects.count()}")
print("="*50)
