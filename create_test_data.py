#!/usr/bin/env python
"""Smart School ERP - Données de test complètes."""
import os, sys, django, random
from datetime import date, timedelta
from django.db import models

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_school.settings')
sys.path.insert(0, '/home/z/my-project/smart-school-erp')
django.setup()

from django.contrib.auth import get_user_model
from school_classes.models import Niveau, Serie, Classe, Inscription, Etablissement
from subjects.models import Matiere, Affectation
from accounts.models import TeacherProfile, ParentProfile
from students.models import DossierScolaire, HistoriqueScolaire
from timetable.models import CreneauHoraire, EmploiDuTemps, Evenement
from attendance.models import PresenceEleve, PresenceEnseignant
from grades.models import TypeEvaluation, Evaluation, Note
from exams.models import Examen, PlanExamen, Deliberation
from bulletins.models import TypeBulletin, BulletinTemplate, Bulletin, DetailBulletin
from finance.models import TypeFrais, Frais, Paiement, RappelPaiement
from library_app.models import Livre, Emprunt
from discipline.models import TypeSanction, Sanction
from activities.models import TypeActivite, Activite, Participation
from communication.models import TypeNotification, Notification, MessageContact
from documents.models import TypeDocument, Document

User = get_user_model()

def safe_get_or_create(model, lookup, defaults=None, err_prefix=""):
    """Safely get or create with error handling for field mismatches."""
    if defaults is None:
        defaults = {}
    try:
        obj, created = model.objects.get_or_create(**lookup, defaults={k:v for k,v in defaults.items() if not k.startswith('_')})
        return obj, created
    except Exception as e:
        print(f"  ⚠ {err_prefix}: {e}")
        # Try to get existing
        try:
            return model.objects.filter(**lookup).first(), False
        except:
            return None, False

def safe_create(model, defaults, err_prefix=""):
    """Safely create with error handling."""
    try:
        return model.objects.create(**{k:v for k,v in defaults.items() if not k.startswith('_')})
    except Exception as e:
        print(f"  ⚠ {err_prefix}: {str(e)[:80]}")
        return None

print("=" * 60)
print("CRÉATION DES DONNÉES DE TEST - SMART SCHOOL ERP")
print("=" * 60)

# ═══ 1. ÉTABLISSEMENT ═══
print("\n[1] Établissement...")
safe_get_or_create(Etablissement, {"nom": "Lycée Moderne d'Abobo"}, {
    "slogan": "Excellence et Rigueur",
    "adresse": "Zone 4, Abobo, Abidjan",
    "telephone": "+225 27 30 40 50 60",
    "email": "contact@lycee-abobo.ci",
    "annee_scolaire_courante": "2025-2026",
    "directeur_nom": "M. Koné Ibrahim",
    "ville": "Abidjan", "bp": "BP 1234 Abidjan 01",
}, "Etablissement")
print("   ✓ OK")

# ═══ 2. NIVEAUX ET SÉRIES ═══
print("\n[2] Niveaux et séries...")
for nd in [{"nom": "6ème", "ordre": 1}, {"nom": "5ème", "ordre": 2}, {"nom": "4ème", "ordre": 3}, {"nom": "3ème", "ordre": 4}, {"nom": "2nde", "ordre": 5}, {"nom": "1ère", "ordre": 6}, {"nom": "Terminale", "ordre": 7}]:
    safe_get_or_create(Niveau, {"nom": nd["nom"]}, {"ordre": nd["ordre"]})
for sd in [{"nom": "A", "description": "Littéraire"}, {"nom": "C", "description": "Scientifique"}, {"nom": "D", "description": "Math-Physique"}, {"nom": "E", "description": "Technique"}]:
    safe_get_or_create(Serie, {"nom": sd["nom"]}, {"description": sd["description"]})
print(f"   ✓ {Niveau.objects.count()} niveaux, {Serie.objects.count()} séries")

# ═══ 3. CLASSES ═══
print("\n[3] Classes...")
created_classes = []
for cn, nn in [("6ème A","6ème"),("6ème B","6ème"),("5ème A","5ème"),("5ème B","5ème"),("4ème A","4ème"),("3ème A","3ème"),("3ème A1","3ème"),("2nde C","2nde"),("2nde D","2nde"),("1ère S","1ère"),("Tle C","Terminale"),("Tle D","Terminale")]:
    niveau = Niveau.objects.filter(nom=nn).first()
    if not niveau: continue
    c, _ = safe_get_or_create(Classe, {"nom": cn}, {"niveau": niveau, "capacite": 45, "effectif": 0, "annee_scolaire": "2025-2026"}, f"Classe {cn}")
    if c: created_classes.append(c)
print(f"   ✓ {len(created_classes)} classes")

# ═══ 4. UTILISATEURS ═══
print("\n[4] Utilisateurs...")
def mkuser(username, email, fn, ln, role, mat, sexe="M", **kw):
    try:
        return User.objects.get(username=username)
    except User.DoesNotExist:
        u = User(username=username, email=email, first_name=fn, last_name=ln, role=role, matricule=mat, sexe=sexe, is_active=True)
        u.set_password("Password@123")
        u.save()
        return u

mkuser("admin","admin@smartschool.ci","Admin","System","super_admin","ADM-2025-0001")
mkuser("directeur","directeur@smartschool.ci","Ibrahim","Koné","directeur","DIR-2025-0001")
mkuser("censeur","censeur@smartschool.ci","Yao","N'Guessan","censeur","CEN-2025-0001")
mkuser("surveillant","surveillant@smartschool.ci","Moussa","Diarra","surveillant","SUR-2025-0001")
mkuser("comptable","comptable@smartschool.ci","Aminata","Koffi","comptable","CMP-2025-0001")
mkuser("secretaire","secretaire@smartschool.ci","Affoué","Bamba","secretaire","SEC-2025-0001")

ens_data = [("M.","Koné","Français","kone.fr"),("Mme","Touré","Mathématiques","toure.ma"),("M.","Diallo","Physique-Chimie","diallo.pc"),("M.","Ouattara","HG","ouattara.hg"),("Mme","Coulibaly","Anglais","coulibaly.an"),("M.","Bamba","SVT","bamba.svt"),("M.","Keita","EPS","keita.eps"),("M.","Sylla","Philosophie","sylla.ph"),("Mme","Dembélé","Espagnol","dembele.es"),("M.","Camara","Informatique","camara.inf"),("M.","Traoré","EC","traore.ec")]
enseignants = []
for title, last, spec, uname in ens_data:
    sexe = "F" if title == "Mme" else "M"
    u = mkuser(uname, f"{uname}@smartschool.ci", title.replace(".",""), last, "enseignant", f"ENS-2025-{random.randint(1000,9999)}", sexe=sexe)
    TeacherProfile.objects.get_or_create(user=u, defaults={"specialite": spec, "grade": "Certifié", "date_embauche": date(2020, 9, 1)})
    enseignants.append(u)
print(f"   ✓ {len(enseignants)} enseignants")

prenoms_m = ["Alassane","Ibrahim","Moussa","Kouamé","Yao","Konan","Aka","Bamba","Doumbia","Coulibaly","Koffi","Adama","Seydou","Bakary","Oumar"]
prenoms_f = ["Aminata","Fatou","Mariam","Awa","Kadiatou","Affoué","Bintou","Djenaba","Fanta","Ramatoulaye","Aïssata","Hawa","Korotoumou","Mariame","Djamila"]
noms = ["Koné","Traoré","Ouattara","Diallo","Konaté","Coulibaly","Bamba","Kouyaté","Touré","Camara","Dembélé","Keita","Sylla","Diabaté","Cissé"]

created_students = []
for i in range(30):
    sexe = random.choice(["M","F"])
    prenom = random.choice(prenoms_m if sexe=="M" else prenoms_f)
    nom = random.choice(noms)
    mat = f"ELE-2025-{1000+i}"
    uname = f"eleve.{1000+i}"
    classe = random.choice(created_classes)
    u = mkuser(uname, f"{uname}@smartschool.ci", prenom, nom, "eleve", mat, sexe=sexe)
    safe_get_or_create(Inscription, {"eleve": u, "classe": classe, "annee_scolaire": "2025-2026"}, {"statut": "actif", "date_inscription": date(2025, 9, 1)}, f"Inscription {uname}")
    safe_create(DossierScolaire, {"eleve": u, "statut": "actif"}, f"Dossier {uname}")
    created_students.append((u, classe))
    # Parent
    pu = mkuser(f"parent.{1000+i}", f"parent.{1000+i}@smartschool.ci", random.choice(prenoms_m), nom, "parent", f"PAR-2025-{2000+i}")
    ParentProfile.objects.get_or_create(parent=pu, eleve=u, defaults={"relation": random.choice(["Père","Mère"])})

for c in created_classes:
    c.effectif = Inscription.objects.filter(classe=c, statut="actif").count()
    c.save(update_fields=["effectif"])
print(f"   ✓ {len(created_students)} élèves, 30 parents")

# ═══ 5. AFFECTATIONS ═══
print("\n[5] Affectations...")
matieres = list(Matiere.objects.all())
cnt = 0
for ens in enseignants:
    tp = getattr(ens, 'teacher_profile', None)
    if not tp: continue
    emats = [m for m in matieres if any(w in m.nom.lower() for w in tp.specialite.lower().split())] or random.sample(matieres, min(2, len(matieres)))
    for mat in emats:
        for cls in random.sample(created_classes, min(3, len(created_classes))):
            Affectation.objects.get_or_create(enseignant=ens, matiere=mat, classe=cls, annee_scolaire="2025-2026")
            cnt += 1
print(f"   ✓ {cnt} affectations")

# ═══ 6. EMPLOI DU TEMPS ═══
print("\n[6] Emploi du temps...")
jours = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi"]
heures = [("08:00","09:00"),("09:00","10:00"),("10:15","11:15"),("11:15","12:15"),("14:00","15:00"),("15:00","16:00")]
cnt = 0
for cls in created_classes[:6]:
    for j in jours:
        for h in heures:
            affs = Affectation.objects.filter(classe=cls)
            if affs.exists():
                a = random.choice(affs)
                safe_get_or_create(EmploiDuTemps, {"classe": cls, "jour": j, "heure_debut": h[0], "heure_fin": h[1]}, {"enseignant": a.enseignant, "matiere": a.matiere, "salle": f"Salle {random.randint(1,20)}"}, "EDT")
                cnt += 1
print(f"   ✓ {cnt} séances")

# ═══ 7. PRÉSENCES ═══
print("\n[7] Présences...")
today = date.today()
cnt = 0
for u, _ in created_students:
    for i in range(10):
        d = today - timedelta(days=i*2+1)
        if d.weekday() >= 5: continue
        statut = random.choices(["present","absent","retard"], weights=[80,15,5])[0]
        PresenceEleve.objects.get_or_create(eleve=u, date=d, defaults={"statut": statut})
        cnt += 1
for ens in enseignants:
    for i in range(10):
        d = today - timedelta(days=i*2+1)
        if d.weekday() >= 5: continue
        PresenceEnseignant.objects.get_or_create(enseignant=ens, date=d, defaults={"statut": random.choices(["present","absent","retard"], weights=[90,7,3])[0]})
print(f"   ✓ {cnt} présences élèves")

# ═══ 8. NOTES ═══
print("\n[8] Notes...")
for te_code, te_nom, coef in [("DV1","Devoir 1",1),("DV2","Devoir 2",1),("COMP1","Composition 1er Sem",2)]:
    safe_get_or_create(TypeEvaluation, {"code": te_code}, {"nom": te_nom, "coefficient": coef})

cnt = 0
for u, cls in created_students:
    affs = Affectation.objects.filter(classe=cls, annee_scolaire="2025-2026")[:5]
    for aff in affs:
        for te_code in ["DV1","DV2","COMP1"]:
            te = TypeEvaluation.objects.filter(code=te_code).first()
            if not te: continue
            ed = today - timedelta(days=random.randint(10,120))
            ev, _ = safe_get_or_create(Evaluation, {"matiere": aff.matiere, "classe": cls, "type_evaluation": te, "date_evaluation": ed}, {"enseignant": aff.enseignant, "trimestre": 1, "annee_scolaire": "2025-2026"}, "Eval")
            if ev:
                Note.objects.get_or_create(evaluation=ev, eleve=u, defaults={"note": round(random.uniform(5,20),2), "appreciation": random.choice(["Bien","Assez bien","Insuffisant","Très bien","Excellent"])})
                cnt += 1
print(f"   ✓ {cnt} notes")

# ═══ 9. EXAMENS ═══
print("\n[9] Examens...")
for ex_nom, ex_type, ex_deb, ex_fin, ex_tri in [("Composition 1er Trimestre","composition",date(2025,11,10),date(2025,11,21),1),("Examen Blanc","examen_blanc",date(2026,1,12),date(2026,1,23),2),("Composition 2ème Trimestre","composition",date(2026,3,9),date(2026,3,20),2),("Examen de fin d'année","examen_final",date(2026,5,25),date(2026,6,5),3)]:
    ex = safe_create(Examen, {"nom": ex_nom, "annee_scolaire": "2025-2026", "type_examen": ex_type, "date_debut": ex_deb, "date_fin": ex_fin, "trimestre": ex_tri, "statut": "planifie"}, f"Examen {ex_nom}")
    if ex:
        for cls in random.sample(created_classes, min(4, len(created_classes))):
            for mat in random.sample(matieres, min(3, len(matieres))):
                safe_get_or_create(PlanExamen, {"examen": ex, "classe": cls, "matiere": mat}, {"date_examen": ex_deb + timedelta(days=random.randint(0,10)), "heure_debut": "08:00", "duree": 120, "salle": f"Salle {random.randint(1,20)}"}, "PlanEx")
print(f"   ✓ {Examen.objects.count()} examens")

# ═══ 10. BULLETINS ═══
print("\n[10] Bulletins...")
tb, _ = safe_get_or_create(TypeBulletin, {"code": "TRIM1"}, {"nom": "Bulletin 1er Trimestre"})
cnt = 0
for u, cls in created_students:
    notes = Note.objects.filter(eleve=u, evaluation__trimestre=1)
    if not notes.exists(): continue
    moy = round(notes.aggregate(avg=models.Avg('note'))['avg'] or 0, 2)
    mention = "Excellent" if moy >= 16 else ("Très Bien" if moy >= 14 else ("Bien" if moy >= 12 else ("Assez Bien" if moy >= 10 else "Insuffisant")))
    b, created = safe_get_or_create(Bulletin, {"eleve": u, "classe": cls, "type_bulletin": tb, "annee_scolaire": "2025-2026"}, {"trimestre": 1, "moyenne_generale": moy, "rang": random.randint(1,30), "mention": mention, "appreciation_generale": "Bon travail" if moy >= 12 else "Doit fournir plus d'efforts", "effectif_classe": cls.effectif, "date_emission": date(2025,12,20), "statut": "valide"}, f"Bulletin {u.username}")
    if b and created:
        for note in notes[:5]:
            safe_get_or_create(DetailBulletin, {"bulletin": b, "matiere": note.evaluation.matiere}, {"note": note.note, "coefficient": note.evaluation.type_evaluation.coefficient, "appreciation": note.appreciation}, "DetailBul")
    cnt += 1
print(f"   ✓ {cnt} bulletins")

# ═══ 11. FINANCE ═══
print("\n[11] Finance...")
for fn, fm in [("Frais d'inscription",25000),("Scolarité 1er trim",75000),("Scolarité 2ème trim",75000),("Scolarité 3ème trim",75000),("Frais d'examen",10000)]:
    safe_get_or_create(TypeFrais, {"nom": fn}, {"montant": fm, "annee_scolaire": "2025-2026"})

cnt = 0
for u, cls in created_students:
    tf = TypeFrais.objects.first()
    if not tf: continue
    fr, _ = safe_get_or_create(Frais, {"eleve": u, "type_frais": tf, "annee_scolaire": "2025-2026"}, {"montant": tf.montant, "statut": "complet", "date_echeance": date(2025,9,15)}, f"Frais {u.username}")
    if fr:
        safe_get_or_create(Paiement, {"frais": fr}, {"montant_paye": tf.montant, "date_paiement": date(2025,9,1), "mode_paiement": "especes", "statut": "complet", "reference": f"PAY-{1000+cnt}"}, f"Paiement {u.username}")
        cnt += 1
    # Scolarité
    for sc in TypeFrais.objects.filter(nom__contains="Scolarité"):
        paye = random.random() > 0.3
        sc_fr, _ = safe_get_or_create(Frais, {"eleve": u, "type_frais": sc, "annee_scolaire": "2025-2026"}, {"montant": sc.montant, "statut": "complet" if paye else "impaye", "date_echeance": date(2025,11,15)}, f"FraisSC {u.username}")
        if sc_fr and paye:
            safe_get_or_create(Paiement, {"frais": sc_fr}, {"montant_paye": sc.montant, "date_paiement": date(2025,10,1), "mode_paiement": random.choice(["especes","virement","mobile_money"]), "statut": "complet", "reference": f"PAY-{2000+cnt}"}, f"PaiSC {u.username}")
        cnt += 1
print(f"   ✓ {cnt} enregistrements financiers")

# ═══ 12. BIBLIOTHÈQUE ═══
print("\n[12] Bibliothèque...")
for t,a,ib,nb in [("Mathématiques 4ème","Hachette","978-2-01-123456-0",15),("Physique-Chimie 3ème","Nathan","978-2-09-123456-7",12),("Français 5ème","Magnard","978-2-210-123456-4",20),("HG 4ème","Belin","978-2-701-123456-1",10),("Anglais 3ème","Hatier","978-2-218-123456-8",18),("Le Petit Prince","Saint-Exupéry","978-2-07-061275-8",8)]:
    safe_get_or_create(Livre, {"isbn": ib}, {"titre": t, "auteur": a, "nb_exemplaires": nb, "nb_exemplaires_disponibles": nb, "categorie": "Manuel", "langue": "Français"})
for u, _ in created_students[:15]:
    lv = random.choice(list(Livre.objects.all()))
    ed = today - timedelta(days=random.randint(5,60))
    safe_create(Emprunt, {"livre": lv, "emprunteur": u, "date_emprunt": ed, "date_retour_prevue": ed+timedelta(days=14), "date_retour_reelle": ed+timedelta(days=10), "statut": "retourne"}, f"Emprunt {u.username}")
print(f"   ✓ {Livre.objects.count()} livres")

# ═══ 13. DISCIPLINE ═══
print("\n[13] Discipline...")
for sn,sg in [("Avertissement oral","leger"),("Avertissement écrit","moyen"),("Blâme","grave"),("Heures de colle","moyen")]:
    safe_get_or_create(TypeSanction, {"nom": sn}, {"gravite": sg})
for u, _ in random.sample(created_students, min(12, len(created_students))):
    ts = random.choice(list(TypeSanction.objects.all()))
    safe_create(Sanction, {"eleve": u, "type_sanction": ts, "date_sanction": today-timedelta(days=random.randint(1,60)), "motif": random.choice(["Retard répété","Travail non fait","Indiscipline","Absence non justifiée"]), "statut": "actif"}, f"Sanction {u.username}")
print(f"   ✓ {Sanction.objects.count()} sanctions")

# ═══ 14. ACTIVITÉS ═══
print("\n[14] Activités...")
for tc,tn in [("SPORT","Sport"),("CULTURE","Culture"),("SORTIE","Sortie pédagogique"),("CLUB","Club"),("CONCOURS","Concours")]:
    safe_get_or_create(TypeActivite, {"code": tc}, {"nom": tn})
for at, tc, ad, lie, st in [("Interclasses Football","SPORT",date(2026,3,15),"Terrain sportif","planifie"),("Journée Portes Ouvertes","CULTURE",date(2026,2,20),"Lycée","planifie"),("Sortie Musée","SORTIE",date(2026,1,25),"Musée National","termine"),("Concours Maths","CONCOURS",date(2026,4,10),"Amphithéâtre","planifie")]:
    ta = TypeActivite.objects.filter(code=tc).first()
    if not ta: continue
    act = safe_create(Activite, {"titre": at, "type_activite": ta, "date_debut": ad, "date_fin": ad, "lieu": lie, "statut": st, "description": at, "organisateur": User.objects.get(username="surveillant")}, f"Activité {at}")
    if act:
        for u, _ in random.sample(created_students, min(10, len(created_students))):
            Participation.objects.get_or_create(activite=act, eleve=u, defaults={"statut": "present" if st=="termine" else "inscrit"})
print(f"   ✓ {Activite.objects.count()} activités")

# ═══ 15. COMMUNICATION & DOCUMENTS ═══
print("\n[15] Communication et documents...")
for tc,tn in [("GENERAL","Général"),("PAIEMENT","Paiement"),("EVALUATION","Évaluation")]:
    safe_get_or_create(TypeNotification, {"code": tc}, {"nom": tn})
for nt, nc, tc in [("Réunion parents-professeurs","Une réunion est prévue le 15 mai 2026.","GENERAL"),("Rappel paiement","Merci de régler les frais avant le 30 avril.","PAIEMENT"),("Résultats compositions","Les résultats du 1er trimestre sont disponibles.","EVALUATION")]:
    t = TypeNotification.objects.filter(code=tc).first()
    if t:
        safe_create(Notification, {"titre": nt, "contenu": nc, "type_notification": t, "date_notification": today-timedelta(days=random.randint(1,30)), "statut": "lu", "destinataire": "tous"}, f"Notif {nt}")
for td,tn in [("CERT_SCOL","Certificat de scolarité"),("REL_NOTES","Relevé de notes"),("ATTEST","Attestation")]:
    safe_get_or_create(TypeDocument, {"code": td}, {"nom": tn})
for u, cls in created_students[:10]:
    td = TypeDocument.objects.filter(code="CERT_SCOL").first()
    if td:
        safe_create(Document, {"eleve": u, "type_document": td, "titre": f"Certificat - {u.first_name} {u.last_name}", "description": f"Année 2025-2026, {cls.nom}", "date_document": today, "statut": "valide"}, f"Doc {u.username}")

# Events
for en, ed, ec in [("Rentrée scolaire",date(2025,9,8),"blue"),("Toussaint",date(2025,10,25),"orange"),("Fin 1er trim",date(2025,12,19),"green"),("Réentrée 2ème trim",date(2026,1,5),"blue"),("Pâques",date(2026,3,30),"orange"),("Fin année",date(2026,6,30),"green")]:
    safe_get_or_create(Evenement, {"titre": en, "date_debut": ed}, {"date_fin": ed, "type_evenement": "scolaire", "description": en})
print(f"   ✓ OK")

print("\n" + "=" * 60)
print("✅ Toutes les données de test ont été créées !")
print("=" * 60)
print(f"\nRésumé:")
print(f"  Utilisateurs: {User.objects.count()} (élèves: {User.objects.filter(role='eleve').count()}, enseignants: {User.objects.filter(role='enseignant').count()}, parents: {User.objects.filter(role='parent').count()})")
print(f"  Classes: {Classe.objects.count()} | Matières: {Matiere.objects.count()}")
print(f"  Inscriptions: {Inscription.objects.count()} | Affectations: {Affectation.objects.count()}")
print(f"  Emploi du temps: {EmploiDuTemps.objects.count()} | Présences: {PresenceEleve.objects.count()}")
print(f"  Notes: {Note.objects.count()} | Bulletins: {Bulletin.objects.count()}")
print(f"  Examens: {Examen.objects.count()} | Paiements: {Paiement.objects.count()}")
print(f"  Livres: {Livre.objects.count()} | Sanctions: {Sanction.objects.count()}")
print(f"  Activités: {Activite.objects.count()} | Notifications: {Notification.objects.count()}")
print(f"  Documents: {Document.objects.count()} | Événements: {Evenement.objects.count()}")
print(f"\nIdentifiants de connexion:")
print(f"  admin / Password@123 (Super Admin)")
print(f"  directeur / Password@123")
print(f"  eleve.1000 / Password@123 (Élève)")
print(f"  parent.1000 / Password@123 (Parent)")
