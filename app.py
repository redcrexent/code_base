from flask import Flask, render_template, request, session
from flask_mail import Mail, Message
from flask_session import Session
from code_details import college_details
from code_details import major_details
from quiz_questions import quiz_details
from tensorflow import keras
import pandas as pd
from pathlib import Path
import numpy as np
import warnings
import os
import tensorflow as tf

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("python-dotenv not installed. Install it with: pip install python-dotenv")

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Configure TensorFlow memory usage
gpu_devices = tf.config.experimental.list_physical_devices('GPU')
for device in gpu_devices:
    tf.config.experimental.set_memory_growth(device, True)

# Limit TensorFlow memory usage
tf.config.set_visible_devices([], 'GPU')  # Disable GPU

# Create temp directory at startup
import json
temp_dir = os.path.join(os.getcwd(), 'temp')
os.makedirs(temp_dir, exist_ok=True)
tf_config = tf.compat.v1.ConfigProto()
tf_config.gpu_options.allow_growth = True
tf_config.gpu_options.per_process_gpu_memory_fraction = 0.7
tf.compat.v1.keras.backend.set_session(tf.compat.v1.Session(config=tf_config))

warnings.filterwarnings("ignore")

app = Flask(__name__)

# Configure Flask-Session for file-based session storage
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_FILE_DIR'] = './flask_session/'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_KEY_PREFIX'] = 'bimanic:'
app.config['SESSION_FILE_THRESHOLD'] = 500

Session(app)

# Initialize cleanup scheduler
from cleanup_service import start_cleanup_scheduler
cleanup_scheduler = start_cleanup_scheduler(app=app, temp_dir=temp_dir, flask_session_dir='./flask_session')

app.config['SESSION_COOKIE_SECURE'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = 1800  # 30 minutes

# Initialize mail configuration
mail = Mail()
mail.init_app(app) 
   
# Configuration of mail
app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = os.environ.get("EMAIL_ADDRESS", "your-email@gmail.com")
app.config['MAIL_PASSWORD'] = os.environ.get("EMAIL_PASSWORD", "your-app-password")
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get("EMAIL_ADDRESS", "your-email@gmail.com")
mail = Mail(app)

# Load model lazily - only when needed
model = None

def get_model():
    global model
    if model is None:
        print("Loading model for the first time...")
        model = keras.models.load_model('model_without_scaling_1.h5')
    return model


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/user_details')
def user_details():
    return render_template('user_details.html')

@app.route('/major_selection', methods=['POST'])
def major_selection():
    session['civil_id'] = request.form['civil_id']
    session['gender'] = request.form['gender']
    session['major_program'] = request.form['major_program']
    print(session['civil_id']) 
    print(session['gender']) 
    print(session['major_program']) 

    if session['major_program']=="health" or session['major_program']=="natural_physical_sciences":
        return render_template("entering_marks.html")
    elif session['major_program']=="education":
        return render_template("education_marks.html")
    elif session['major_program']=="management_and_commerce":
        return render_template("management_marks.html")
    elif session['major_program']=="engineering":
        return render_template("engineering_marks.html")
    else:
        return render_template("default_marks.html")


  
@app.route('/predict_colleges', methods=['POST'])
def predict_colleges():
    # Get major_program from session
    major_program = session.get('major_program', '')
    gender = session.get('gender', '')
    
    if major_program=="health" or major_program=="natural_physical_sciences":
        # Store marks in session
        session['pure_maths'] = int(request.form['math'])
        session['applied_maths'] = session['pure_maths']
        session['physics'] = int(request.form['physics'])
        session['chemistry'] = int(request.form['chemistry'])
        session['biology'] = int(request.form['biology'])
        session['english'] = int(request.form['english'])
        session['social_studies'] = int(request.form['social_studies'])
        session['arabic'] = int(request.form['arabic'])
        session['islamic'] = int(request.form['islamic'])
        session['hs'] = int(request.form['hs'])
        session['avm'] = int(request.form['avm'])
        
        # Get values for processing
        pure_maths = session['pure_maths']
        applied_maths = session['applied_maths']
        physics = session['physics']
        chemistry = session['chemistry']
        biology = session['biology']
        english = session['english']
        social_studies = session['social_studies']
        arabic = session['arabic']
        islamic = session['islamic']
        hs = session['hs']
        avm = session['avm']
        physical_education = 0
        fine_arts = 0
        music = 0

        if (pure_maths==0 or pure_maths>=50) and (applied_maths==0 or applied_maths>=50) and (physics==0 or physics>=50) and (chemistry==0 or chemistry>=50) and (biology==0 or biology>=50) and (english==0 or english>=50) and (social_studies==0 or social_studies>=50) and (arabic==0 or arabic>=50) and (islamic==0 or islamic>=50) and (hs==0 or hs>=50) and (avm==0 or avm>=50):

    
            final=college_details.get_details(pure_maths,applied_maths,physics,chemistry,biology,english,social_studies,arabic,islamic,hs,physical_education,fine_arts,music,gender,major_program,avm)
           
            if len(final[0])!=0:
                return render_template("display.html",list_1=final[0],list_2=final[1],list_3=final[2],list_4=final[3],list_5=final[4])
   
            else:
                return render_template("display_not1.html")


        else:
            return render_template("display_not.html")
    elif major_program=="education":
        # Store marks in session
        session['pure_maths'] = int(request.form['math'])
        session['applied_maths'] = session['pure_maths']
        session['physics'] = int(request.form['physics'])
        session['chemistry'] = int(request.form['chemistry'])
        session['biology'] = int(request.form['biology'])
        session['english'] = int(request.form['english'])
        session['social_studies'] = int(request.form['social_studies'])
        session['arabic'] = int(request.form['arabic'])
        session['islamic'] = int(request.form['islamic'])
        session['physical_education'] = int(request.form['physical_education'])
        session['fine_arts'] = int(request.form['fine_arts'])
        session['music'] = int(request.form['music'])
        session['avm'] = int(request.form['avm'])
        
        # Get values for processing
        pure_maths = session['pure_maths']
        applied_maths = session['applied_maths']
        physics = session['physics']
        chemistry = session['chemistry']
        biology = session['biology']
        english = session['english']
        social_studies = session['social_studies']
        arabic = session['arabic']
        islamic = session['islamic']
        physical_education = session['physical_education']
        fine_arts = session['fine_arts']
        music = session['music']
        avm = session['avm']
        hs = 0

        if (pure_maths==0 or pure_maths>=50) and (physical_education==0 or physical_education>=50) and (fine_arts==0 or fine_arts>=50) and (music==0 or music>=50) and(applied_maths==0 or applied_maths>=50) and (physics==0 or physics>=50) and (chemistry==0 or chemistry>=50) and (biology==0 or biology>=50) and (english==0 or english>=50) and (social_studies==0 or social_studies>=50) and (arabic==0 or arabic>=50) and (islamic==0 or islamic>=50) and (avm==0 or avm>=50):

    
            final=college_details.get_details(pure_maths,applied_maths,physics,chemistry,biology,english,social_studies,arabic,islamic,hs,physical_education,fine_arts,music,gender,major_program,avm)
            if len(final[0])!=0:
               return render_template("display.html",list_1=final[0],list_2=final[1],list_3=final[2],list_4=final[3],list_5=final[4])
            else:
               return render_template("display_not1.html")

        else:
            return render_template("display_not.html")
    elif major_program=="management_and_commerce":
        # Store marks in session
        session['pure_maths'] = int(request.form['math'])
        session['applied_maths'] = session['pure_maths']
        session['physics'] = int(request.form['physics'])
        session['chemistry'] = int(request.form['chemistry'])
        session['biology'] = int(request.form['biology'])
        session['english'] = int(request.form['english'])
        session['social_studies'] = int(request.form['social_studies'])
        session['arabic'] = int(request.form['arabic'])
        session['islamic'] = int(request.form['islamic'])
        session['hs'] = int(request.form['ba'])
        session['avm'] = int(request.form['avm'])
        
        # Get values for processing
        pure_maths = session['pure_maths']
        applied_maths = session['applied_maths']
        physics = session['physics']
        chemistry = session['chemistry']
        biology = session['biology']
        english = session['english']
        social_studies = session['social_studies']
        arabic = session['arabic']
        islamic = session['islamic']
        hs = session['hs']
        avm = session['avm']
        physical_education = 0
        fine_arts = 0
        music = 0

        if (pure_maths==0 or pure_maths>=50) and (applied_maths==0 or applied_maths>=50) and (physics==0 or physics>=50) and (chemistry==0 or chemistry>=50) and (biology==0 or biology>=50) and (english==0 or english>=50) and (social_studies==0 or social_studies>=50) and (arabic==0 or arabic>=50) and (islamic==0 or islamic>=50) and (hs==0 or hs>=50) and (avm==0 or avm>=50):

    
            final=college_details.get_details(pure_maths,applied_maths,physics,chemistry,biology,english,social_studies,arabic,islamic,hs,physical_education,fine_arts,music,gender,major_program,avm)
            if len(final[0])!=0:
               return render_template("display.html",list_1=final[0],list_2=final[1],list_3=final[2],list_4=final[3],list_5=final[4])
            else:
               return render_template("display_not1.html")

        else:
            return render_template("display_not.html")



    elif major_program=="engineering":
        # Store marks in session
        session['pure_maths'] = int(request.form['math'])
        session['applied_maths'] = session['pure_maths']
        session['physics'] = int(request.form['physics'])
        session['chemistry'] = int(request.form['chemistry'])
        session['biology'] = int(request.form['biology'])
        session['english'] = int(request.form['english'])
        session['social_studies'] = int(request.form['social_studies'])
        session['arabic'] = int(request.form['arabic'])
        session['islamic'] = int(request.form['islamic'])
        session['ed'] = int(request.form['ed'])
        session['me'] = int(request.form['me'])
        session['avm'] = int(request.form['avm'])
        
        # Get values for processing
        pure_maths = session['pure_maths']
        applied_maths = session['applied_maths']
        physics = session['physics']
        chemistry = session['chemistry']
        biology = session['biology']
        english = session['english']
        social_studies = session['social_studies']
        arabic = session['arabic']
        islamic = session['islamic']
        ed = session['ed']
        me = session['me']
        avm = session['avm']
        hs = 0
        physical_education = 0
        fine_arts = 0
        music = 0

        if (pure_maths==0 or pure_maths>=50) and (applied_maths==0 or applied_maths>=50) and (physics==0 or physics>=50) and (chemistry==0 or chemistry>=50) and (biology==0 or biology>=50) and (english==0 or english>=50) and (social_studies==0 or social_studies>=50) and (arabic==0 or arabic>=50) and (islamic==0 or islamic>=50) and (hs==0 or hs>=50) and (avm==0 or avm>=50) and (ed==0 or ed>=50) and (me==0 or me>=50):

    
            final=college_details.get_details(pure_maths,applied_maths,physics,chemistry,biology,english,social_studies,arabic,islamic,hs,physical_education,fine_arts,music,gender,major_program,avm,ed,me)

            if len(final[0])!=0:
                print(final[0])
                return render_template("display.html",list_1=final[0],list_2=final[1],list_3=final[2],list_4=final[3],list_5=final[4])
            else:
                return render_template("display_not1.html")

        else:
            return render_template("display_not.html")

    else:
        # Store marks in session
        session['pure_maths'] = int(request.form['math'])
        session['applied_maths'] = session['pure_maths']
        session['physics'] = int(request.form['physics'])
        session['chemistry'] = int(request.form['chemistry'])
        session['biology'] = int(request.form['biology'])
        session['english'] = int(request.form['english'])
        session['social_studies'] = int(request.form['social_studies'])
        session['arabic'] = int(request.form['arabic'])
        session['islamic'] = int(request.form['islamic'])
        session['avm'] = int(request.form['avm'])
        
        # Get values for processing
        pure_maths = session['pure_maths']
        applied_maths = session['applied_maths']
        physics = session['physics']
        chemistry = session['chemistry']
        biology = session['biology']
        english = session['english']
        social_studies = session['social_studies']
        arabic = session['arabic']
        islamic = session['islamic']
        avm = session['avm']
        hs = 0
        physical_education = 0
        fine_arts = 0
        music = 0

        if (pure_maths==0 or pure_maths>=50) and (applied_maths==0 or applied_maths>=50) and (physics==0 or physics>=50) and (chemistry==0 or chemistry>=50) and (biology==0 or biology>=50) and (english==0 or english>=50) and (social_studies==0 or social_studies>=50) and (arabic==0 or arabic>=50) and (islamic==0 or islamic>=50) and (hs==0 or hs>=50) and (avm==0 or avm>=50):

    
            final=college_details.get_details(pure_maths,applied_maths,physics,chemistry,biology,english,social_studies,arabic,islamic,hs,physical_education,fine_arts,music,gender,major_program,avm)

            if len(final[0])!=0:
          
                return render_template("display.html",list_1=final[0],list_2=final[1],list_3=final[2],list_4=final[3],list_5=final[4])
            else:
                return render_template("display_not1.html")

        else:
            return render_template("display_not.html")

@app.route('/api/autofill_marks', methods=['POST'])
def autofill_marks():
    """API endpoint to receive marks data from external Flask app"""
    try:
        request_data = request.get_json()
        
        # Validate that we have marks data and session_id
        if not request_data or 'marks_data' not in request_data or 'session_id' not in request_data:
            return {'success': False, 'error': 'No marks data or session_id provided'}, 400
        
        marks_data = request_data['marks_data']
        session_id = request_data['session_id']
        
        # Use global temp_dir
        
        # Save marks data to JSON file with session_id as filename
        json_file_path = os.path.join(temp_dir, f'{session_id}.json')
        with open(json_file_path, 'w') as f:
            json.dump(marks_data, f)
        
        return {
            'success': True, 
            'message': 'Marks data received successfully',
            'session_id': session_id,
            'redirect_url': f'/entering_marks?session_id={session_id}'
        }, 200
        
    except Exception as e:
        return {'success': False, 'error': str(e)}, 500

@app.route('/entering_marks')
def entering_marks_with_autofill():
    """Modified entering_marks route to handle autofill"""
    session_id = request.args.get('session_id')
    autofill_data = {}  # Change to empty dict instead of None
    
    if session_id:
        try:
            json_file_path = os.path.join(temp_dir, f'{session_id}.json')
            
            if os.path.exists(json_file_path):
                with open(json_file_path, 'r') as f:
                    data = json.load(f)
                    # Extract the first (and likely only) item from the list
                    if data and len(data) > 0:
                        autofill_data = data[0]
        except Exception as e:
            print(f"Error reading autofill data: {e}")
    
    return render_template('model_2_entering_marks_new.html', autofill_data=autofill_data)


@app.route('/marks_entering', methods=['POST'])
def marks_entering():
    # Initialize data structure in session instead of global
    session['d'] = {'MATH': 0, 'SOCIAL_STUDIES_CIVICS': 0, 'SCIENCE': 0, 'GEOGRAPHY': 0, 'PHYSICS': 0, 'ISLAMIC_EDUCATION': 0, 'ARABIC_LANGUAGE': 0, 'BIOLOGY': 0, 'CHEMISTRY': 0, 'ENGLISH_LANGUAGE': 0, 'IT_AND_COMMUNICATION': 0, 'DRAWING': 0, 'ART': 0, 'MUSIC_SKILLS': 0, 'MECHANICAL_ENGINEER': 0, 'ENGINEERING_DRAWING': 0, 'BUSINESS': 0, 'HEALTH': 0, 'BS001': 0, 'BS002': 0, 'BS006': 0, 'BS008': 0, 'BS009': 0, 'BS010': 0, 'BS011': 0, 'BS012': 0, 'BS013': 0, 'BS014': 0, 'BS015': 0, 'BS017': 0, 'BS018': 0, 'BS019': 0, 'BS020': 0, 'BS021': 0, 'BS023': 0, 'BS024': 0, 'BS026': 0, 'BS027': 0, 'BS029': 0, 'BS030': 0, 'BS031': 0, 'BS032': 0, 'BS033': 0, 'BS034': 0, 'BS035': 0, 'BS036': 0, 'BS037': 0, 'BS038': 0, 'BS039': 0, 'BS040': 0, 'BS041': 0, 'BS042': 0, 'BS043': 0, 'BS044': 0, 'BS045': 0, 'BS046': 0, 'BS051': 0, 'BS053': 0, 'BS054': 0, 'BS056': 0, 'BS061': 0, 'BS063': 0, 'BS071': 0, 'BS072': 0, 'BS075': 0, 'BS076': 0, 'BS077': 0, 'BS083': 0, 'BS084': 0, 'BS085': 0, 'BS086': 0, 'BS087': 0, 'BS088': 0, 'BS089': 0, 'BS090': 0, 'BS091': 0, 'BS092': 0, 'BS093': 0, 'BS094': 0, 'BS097': 0, 'BS108': 0, 'BS112': 0, 'BS117': 0, 'BS118': 0, 'BS119': 0, 'BS126': 0, 'BS136': 0, 'BS137': 0, 'BS138': 0, 'BS139': 0, 'BS140': 0, 'BS148': 0, 'BS149': 0, 'BS168': 0, 'BS176': 0, 'BS177': 0, 'BS178': 0, 'BS179': 0, 'BS186': 0, 'BS187': 0, 'BS188': 0, 'BS196': 0, 'BS197': 0, 'BS198': 0, 'BS200': 0, 'BS206': 0, 'BS207': 0, 'BS208': 0, 'BS209': 0, 'BS210': 0, 'BS211': 0, 'BS212': 0, 'BS215': 0, 'BS216': 0, 'BS217': 0, 'BS219': 0, 'BS220': 0, 'BS221': 0, 'BS222': 0, 'BS223': 0, 'BS224': 0, 'BS225': 0, 'BS226': 0, 'BS227': 0, 'BS228': 0, 'BS229': 0, 'BS230': 0, 'BS231': 0, 'BS232': 0, 'BS233': 0, 'BS234': 0, 'BS236': 0, 'BS237': 0, 'BS240': 0, 'BS241': 0, 'BS242': 0, 'BS244': 0, 'BS246': 0, 'BS248': 0, 'BS249': 0, 'BS256': 0, 'BS257': 0, 'BS260': 0, 'BS261': 0, 'BS265': 0, 'BS266': 0, 'BS268': 0, 'BS270': 0, 'BS271': 0, 'BS272': 0, 'BS273': 0, 'BS274': 0, 'BS276': 0, 'BS278': 0, 'BS279': 0, 'BS280': 0, 'BS281': 0, 'BS282': 0, 'BS285': 0, 'BS286': 0, 'BS287': 0, 'BS289': 0, 'BS290': 0, 'BS291': 0, 'BS293': 0, 'BS295': 0, 'BS322': 0, 'BS325': 0, 'BS326': 0, 'DS002': 0, 'DS003': 0, 'DS004': 0, 'DS010': 0, 'DS011': 0, 'ED006': 0, 'ED007': 0, 'ED008': 0, 'ED009': 0, 'ED010': 0, 'HM001': 0, 'IH001': 0, 'IH002': 0, 'IH003': 0, 'IS003': 0, 'IS004': 0, 'MS004': 0, 'MS005': 0, 'MS006': 0, 'MS007': 0, 'MS008': 0, 'MT001': 0, 'MT002': 0, 'MT003': 0, 'MT004': 0, 'MT005': 0, 'MT009': 0, 'NA001': 0, 'NH001': 0, 'NI001': 0, 'NM001': 0, 'NN001': 0, 'NR001': 0, 'NS001': 0, 'NU001': 0, 'PD010': 0, 'PD011': 0, 'PDO001': 0, 'PDO015': 0, 'PDO016': 0, 'PDO018': 0, 'PDO019': 0, 'PDO020': 0, 'PI005': 0, 'SE003': 0, 'SE004': 0, 'SE005': 0, 'SE007': 0, 'SE008': 0, 'SE009': 0, 'SE010': 0, 'SE012': 0, 'SE017': 0, 'SE021': 0, 'SE044': 0, 'SE063': 0, 'SE416': 0, 'SE920': 0, 'SE921': 0, 'SE922': 0, 'SE924': 0, 'SE925': 0, 'SE926': 0, 'SE930': 0, 'SE967': 0, 'SE968': 0, 'SE969': 0, 'SF002': 0, 'SF004': 0, 'SP001': 0, 'SP002': 0, 'SP003': 0, 'SQ001': 0, 'SQ050': 0, 'SQ055': 0, 'SQ100': 0, 'SQ150': 0, 'SQ200': 0, 'SQ250': 0, 'SQ255': 0, 'SQ300': 0, 'SQ350': 0, 'SQ400': 0, 'SQ410': 0, 'SQ420': 0, 'SQ500': 0, 'SQ550': 0, 'SQ600': 0, 'SQ650': 0, 'SQ660': 0, 'SQ670': 0, 'SQ700': 0, 'SQ780': 0, 'SQ800': 0, 'U0098': 0, 'U0099': 0, 'U0101': 0, 'U0102': 0, 'U0103': 0, 'U0105': 0, 'U0106': 0, 'U0107': 0, 'U0108': 0, 'U0201': 0, 'U0202': 0, 'U0203': 0, 'U0204': 0, 'U0210': 0, 'U0301': 0, 'U0302': 0, 'U0303': 0, 'U0401': 0, 'U0402': 0, 'U0403': 0, 'U0404': 0, 'U0501': 0, 'U0502': 0, 'U0503': 0, 'U0601': 0, 'U0602': 0, 'U0603': 0, 'U0701': 0, 'U0702': 0, 'U0703': 0, 'U0801': 0, 'U0802': 0, 'U0902': 0, 'U0904': 0, 'U0909': 0, 'U1011': 0, 'U1012': 0, 'U1013': 0, 'U1014': 0, 'U1015': 0, 'U1016': 0, 'U1017': 0, 'U1018': 0, 'U1019': 0, 'U1220': 0, 'VC001': 0, 'VC002': 0, 'VC003': 0, 'VC004': 0, 'VC005': 0, 'VC006': 0, 'VC007': 0, 'VC008': 0, 'VC009': 0, 'VC010': 0, 'VC011': 0, 'VC012': 0, 'VC014': 0, 'VC015': 0, 'VC016': 0, 'VC020': 0, 'VC021': 0, 'VC022': 0, 'VC023': 0, 'VC024': 0, 'VC026': 0}

    d = session['d']

    d['MATH']=float(request.form['math'])
  
    d['SOCIAL_STUDIES_CIVICS']=float(request.form['socialstudiescivics'])
    d['SCIENCE']=float(request.form['science'])

    d['GEOGRAPHY']=float(request.form['geography'])
    d['PHYSICS']=float(request.form['physics'])
    d['ISLAMIC_EDUCATION']=float(request.form['islamiceducation'])
    d['ARABIC_LANGUAGE']=float(request.form['arabiclanguage'])
    d['BIOLOGY']=float(request.form['biology'])
    d['CHEMISTRY']=float(request.form['chemistry'])
    d['ENGLISH_LANGUAGE']=float(request.form['englishlanguage'])
    d['IT_AND_COMMUNICATION']=float(request.form['itandcommunication'])
    
    d['DRAWING']=float(request.form['drawing'])
    d['ART']=float(request.form['art'])
    d['MUSIC_SKILLS']=float(request.form['music_skills'])
    d['MECHANICAL_ENGINEER']=float(request.form['mechanical_engineer'])
    d['ENGINEERING_DRAWING']=float(request.form['engineering_drawing'])
    d['BUSINESS']=float(request.form['businesstudies'])
   
    # Update session with modified data
    session['d'] = d

    checking_marks=list(d.values())[:20]
    for _ in checking_marks:
        if _>0 and _<50:
            return render_template("display_not_model_2.html")

    selection=str(request.form['selection'])
    if selection=="math" or selection=="puremath":
        return render_template("model_2_entering_marks_new_choices_pm.html")
    else:
        return render_template("model_2_entering_marks_new_choices_am.html")

    

@app.route('/predict', methods=['POST'])
def predict():
    try:
        print("Starting prediction process...")
        n_l=['PDO001','SE967','SE968','SE969','PDO015','PDO016','PDO018','PDO019','PDO020','DS011','BS045','PD011']

        # Get data structure from session
        d = session.get('d', {})

        ch1=str(request.form['c1'])
        ch2=str(request.form['c2'])
        ch3=str(request.form['c3'])
        
        print(f"Selected choices: {ch1}, {ch2}, {ch3}")

        if ch1 in n_l:
            ch1='PDO001'
        if ch2 in n_l:
            ch2='PDO001'
        if ch3 in n_l:
            ch3='PDO001'

        d[ch1]=100
        d[ch2]=100
        d[ch3]=100
        
        # Store updated data back to session
        session['d'] = d
       
        # Create dataframe and prepare data
        t=pd.DataFrame(d, index=[0])
        data=t.loc[0].values
        data=data.reshape(-1,329)
        
        # Get model and make prediction with timeout handling
        print("Getting model and making prediction...")
        current_model = get_model()
        
        # Use a smaller batch size to reduce memory usage
        y_hat = current_model.predict(data, batch_size=1, verbose=1)
        y_hat = np.argmax(y_hat, axis=1)
        p=y_hat[0]+1
        print(f"Prediction complete: {p}")
    except Exception as e:
        print(f"Error in prediction: {str(e)}")
        # Return an error page if prediction fails
        return render_template("error.html", error_message=f"An error occurred during prediction: {str(e)}")

    d[ch1]=0
    d[ch2]=0
    d[ch3]=0
    
    # Store updated data back to session
    session['d'] = d
    
    if p==1:
        c_c=ch1 
        choice_d=major_details.get_major_details([c_c])
        print(choice_d)
        temp_choice=choice_d[c_c] 
        session['p_name'] = temp_choice[0] 
        session['m_name'] = temp_choice[4] 
        session['h_name'] = temp_choice[1]
        session['choice_q'] = c_c
        session['major_q'] = temp_choice[4]  # m_name
        session['quiz_mode'] = temp_choice[4]  # m_name
        session['college'] = temp_choice[1]  # h_name

    elif p==2:
        c_c=ch2
        choice_d=major_details.get_major_details([c_c])
        print(choice_d)
        temp_choice=choice_d[c_c] 
        session['p_name'] = temp_choice[0] 
        session['m_name'] = temp_choice[4] 
        session['h_name'] = temp_choice[1]
        session['choice_q'] = c_c
        session['major_q'] = temp_choice[4]  # m_name
        session['quiz_mode'] = temp_choice[4]  # m_name
        session['college'] = temp_choice[1]  # h_name

    elif p==3:
        c_c=ch3 
        choice_d=major_details.get_major_details([c_c])
        print(choice_d)
        temp_choice=choice_d[c_c] 
        session['p_name'] = temp_choice[0] 
        session['m_name'] = temp_choice[4]
        session['h_name'] = temp_choice[1]
        session['choice_q'] = c_c
        session['major_q'] = temp_choice[4]  # m_name
        session['quiz_mode'] = temp_choice[4]  # m_name
        session['college'] = temp_choice[1]  # h_name
        
    elif p==4:
        c_c="Not Eligible"
        session['p_name'] = "Not Available in Majors List"
        session['m_name'] = "Not Available in Majors List"
        session['h_name'] = "Not Eligible"
        session['choice_q'] = c_c
        session['major_q'] = "Not Available in Majors List"  # m_name
        session['quiz_mode'] = "Not Available in Majors List"  # m_name
        session['college'] = "Not Eligible"  # h_name
    
    print(session.get('major_q', ''))

    return render_template('after_model2.html',pred=p,p_name=session.get('p_name', ''),m_name=session.get('m_name', ''),c_c=c_c,college=session.get('college', ''))


@app.route('/aptitude_redirect',methods=['POST','GET'])
def aptitude_redirect():
    return render_template('get_grade_of_student.html')

@app.route('/quiz_redirect',methods=['POST','GET'])
def quiz_redirect():
    grade=str(request.form['grade'])
    session['grade'] = grade  # Store grade in session
    if grade=="grade_11" or grade=="grade_12":
        global questions
        global answers
        global m_questions
        global m_answers
        global major_q
        
        # Get major_q from session
        major_q = session.get('major_q', '')
        
        quiz_list=["Natural and Physical Sciences","Information Technology","Engineering and Related Technologies","Architecture and building","Agriculture, environmental and related studies","Health","Education","Management and commerce","Society and Culture","Religion and philosophy","Creative Arts"]
        m_questions,m_answers=quiz_details.quiz_q("Maths")
        
        # Store in session for validate_quiz function
        session['m_questions'] = m_questions
        session['m_answers'] = m_answers
        
        if major_q in quiz_list:
            questions,answers=quiz_details.quiz_q(major_q)
            
            # Store in session for validate_quiz function
            session['questions'] = questions
            session['answers'] = answers
            session['flag'] = 0

            return render_template('default_quiz.html',data=questions,m_data=m_questions,major_q=major_q)
        else:
            global flag
            flag=1
            session['flag'] = 1
            m_questions,m_answers=quiz_details.quiz_q("Maths")
            
            # Store updated m_questions and m_answers in session
            session['m_questions'] = m_questions
            session['m_answers'] = m_answers

            return render_template('default_quiz_maths.html',data=questions,m_data=m_questions,major_q=major_q)
    
    else:
        return render_template('co_curricular.html')



    



@app.route('/validate_quiz',methods=['POST','GET'])
def validate_quiz():
    apti_flag=0

    result = 0
    total = 0
    flag = session.get('flag', 0)
    questions = session.get('questions', [])
    answers = session.get('answers', [])
    m_questions = session.get('m_questions', [])
    m_answers = session.get('m_answers', [])
    
    if flag==0:
        for question in questions:
            if request.form[question.get('id')] == answers[result]:
                total += 1
            result += 1

    result=0
    for question in m_questions:
        if request.form[question.get('id')] == m_answers[result]:
            total += 1
        result += 1

    print("Total:",total)
    if total>=(10):
        aptitude_result="The results of aptitude shows that you are eligible to perform in this speciality"
        session['aptitude_result'] = aptitude_result
        apti_flag=1
        return render_template('quiz_result.html',
                             major_q=session.get('major_q', ''),
                             choice_q=session.get('choice_q', ''),
                             text=aptitude_result,
                             p_name=session.get('p_name', ''),
                             college=session.get('college', ''),
                             apti_flag=apti_flag)

    aptitude_result="The results of aptitude shows that you are not eligible to perform in this speciality"
    session['aptitude_result'] = aptitude_result
    
    return render_template('quiz_result.html',
                         major_q=session.get('major_q', ''),
                         choice_q=session.get('choice_q', ''),
                         text=aptitude_result,
                         p_name=session.get('p_name', ''),
                         college=session.get('college', ''),
                         apti_flag=apti_flag)




@app.route('/co_curricular')
def co_curricular():
    return render_template('co_curricular.html')

@app.route('/report',methods=['POST','GET'])

def report():
    extra_flag=0
    co_flag=0
    apti_flag=0

    curricular_text=""
    length=0
    
    # Handle GET requests by using session data instead of form data
    if request.method == 'GET':
        q1_curricular = session.get('q1_curricular', 'no')
        q2_curricular = session.get('q2_curricular', 'no')
        
        # Set flags based on session data for GET requests
        if q1_curricular == 'yes':
            extra_flag = 1
        if q2_curricular == 'yes':
            co_flag = 1
    else:
        # Handle POST requests with form data
        q1_curricular=str(request.form['question1_c'])
        session['q1_curricular'] = q1_curricular
        session['co_curricular1'] = "You have not Participated in any co curricular activities"
        session['extra_curricular'] = "You have not Participated in any extra curricular activities"

        if q1_curricular=='yes':
            session['extra_curricular'] = str(request.form['extracurricular'])
            extra_flag=1

        q2_curricular=str(request.form['question2_c'])
        session['q2_curricular'] = q2_curricular

        if q2_curricular=='yes':
            session['co_curricular1'] = str(request.form['cocurricular'])
            co_flag=1

    aptitude_result = session.get('aptitude_result', '')
    if aptitude_result=="The results of aptitude shows that you are eligible to perform in this speciality":
        aptitude_text="you have performed well in aptitude please keep up the good work"
        apti_flag=1
    else:
        aptitude_text="Aptitude tests are used for the purpose of prediction for future success both in educational and vocational careers  so you need to put more effort to improve your aptitude skills"
        apti_flag=0
    if q1_curricular=='yes' and q2_curricular=='yes':
        curricular_text=" You have participated in both extra and co-curricular activities please keep up the good work"
    elif q1_curricular=='yes' and q2_curricular=='no':
        curricular_text="Participating in extracurricular activities benefits students personal and academic success  and provides opportunities for students to experience the importance of community involvement, so please do participate and improve on your extracurricular activities"

    elif q1_curricular=='no' and q2_curricular=='yes':
        curricular_text=" The purpose of co-curricular activities is to fuel student learning and to build important life skills. Skills built, such as social and leadership skills, can enrich a student's academic experience.So please do participate and improve on your co-curricular activity."

    flag_major = session.get('flag_major', 0)
    if flag_major==1:
        length=1
        session['flag_major'] = 0
    elif flag_major==0:
        length=0



    

    temp_college = session.get('college', '')
    
    ai_guidance_url = os.getenv("AI_GUIDANCE_URL", "https://www.a2mtutornu.com/")
    
    # Get grade from session to determine if aptitude results should be shown
    grade = session.get('grade', '')
    show_aptitude = grade in ['grade_11', 'grade_12']
    
    return render_template('report.html',
                         y_final=session.get('y_final', []),
                         length=length,
                         temp_college=temp_college,
                         aptitude_result=aptitude_result,
                         major_q=session.get('major_q', ''),
                         p_name=session.get('p_name', ''),
                         choice_q=session.get('choice_q', ''),
                         co_curricular=session.get('co_curricular1', ''),
                         extra_curricular=session.get('extra_curricular', ''),
                         aptitude_text=aptitude_text,
                         curricular_text=curricular_text,
                         co_flag=co_flag,
                         extra_flag=extra_flag,
                         apti_flag=apti_flag,
                         show_aptitude=show_aptitude,
                         ai_guidance_url=ai_guidance_url)

@app.route("/send_mail",methods=['POST','GET'])
def send_mail():
   try:
       user=str(request.form['user'])
       
       # Check if email configuration is properly set
       if not app.config.get('MAIL_USERNAME') or app.config['MAIL_USERNAME'] == 'your-email@gmail.com':
           return render_template('mail_error.html', 
                                error_message="Email service not configured. Please set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables.")
       
       msg = Message(
                    'Performance report generated using BIMANIC model',
                    sender=app.config['MAIL_USERNAME'],
                    recipients=[user]
                   )
       mail_text=" "

       temp_college = session.get('college', '')
       choice_q = session.get('choice_q', '')
       y_final = session.get('y_final', [])

       if len(y_final)>0:
           mail_text="Model 1"+"\n"

           for i in y_final:
               mail_text=mail_text+i+"\n"
           mail_text=mail_text+"\n"+"\n"+"Model 2"
      
       choice_q = str(choice_q)
       
       # Extract session variables for better readability
       major_q = session.get('major_q', '')
       p_name = session.get('p_name', '')
       aptitude_result = session.get('aptitude_result', '')
       extra_curricular = session.get('extra_curricular', '')
       co_curricular1 = session.get('co_curricular1', '')

       msg_text = (
           "          Artificial Intelligence-driven Gen-Alpha education guidance indicator to craft quality citizens In the Sultanate of Oman\n"
           f"{mail_text}\n"
           f"Based on your marks and chosen preferred choice, the following Major is offered: {major_q}\n"
           f"Based on your marks and chosen preferred choice, the following programme is offered: {p_name}\n"
           f"Based on your marks and chosen preferred choice, the following Choice Code is offered: {choice_q}\n"
           f"Based on your marks and chosen preferred choice, the following College offered: {temp_college}\n"
           "Aptitude tests are used for the purpose of prediction for further success both in education and vocational careers.\n"
           f"{aptitude_result}\n"
           f"You have participated in the following extracurricular activities: {extra_curricular}\n"
           f"You have participated in the following co-curricular activities: {co_curricular1}\n"
           "Please keep up your good work\n\n"
           "             Thanks for using BIMANIC model. We wish you all the very best.\n\n\n"
           "Note: This is just to help you to select the right specialization. And please note that MOHERI has limited seats and distributed as per the MOHERI regulations"
       )

       msg.body = msg_text
       mail.send(msg)
       return render_template('mail_success.html')
       
   except Exception as e:
       return render_template('mail_error.html', 
                            error_message=f"Failed to send email: {str(e)}. Please check your email configuration.")

@app.route('/health')
def health_check():
    """Health check endpoint for AWS ELB"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "a2mtutor"
    }), 200

if __name__ == '__main__':
    app.run()