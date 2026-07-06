from seleniumbase import SB
import time
import os
from selenium.webdriver.chrome.options import Options as ChromeOptions

from utils.change_names import change_file_name_factura
from utils.donwload_file import descargar_archivo
from utils.time_validation import timer


URL_SRI="https://srienlinea.sri.gob.ec/auth/realms/Internet/protocol/openid-connect/auth?client_id=app-sri-claves-angular&redirect_uri=https%3A%2F%2Fsrienlinea.sri.gob.ec%2Fsri-en-linea%2F%2Fcontribuyente%2Fperfil&state=8be9542f-3987-4feb-8aa3-c4c71d310aa3&nonce=6a055154-aaca-463f-958e-29f0b7b6a6f2&response_mode=fragment&response_type=code&scope=openid"


# ==================== CONFIGURACIÓN DE EMPRESAS ====================
EMPRESAS = {
    "BMI": {
        "ruc": "1791301692001",
        "identificacion": "1720965175",
        "password": "ConverseCLV2026*",
        "nombre_carpeta": "downloaded_files/doc_bmi"
    },
    "ME": {
        "ruc": "0991433686001",
        "identificacion": "1720965175",
        "password": "ConverseCLV2026*",
        "nombre_carpeta": "downloaded_files/doc_me"
    },
    "IG": {
        "ruc": "1791927559001",
        "identificacion": "1720965175",
        "password": "ConverseCLV2026*",
        "nombre_carpeta": "downloaded_files/doc_ig"
    },
    
}

# ==================== GENERAR RUTAS DINÁMICAS ====================
def get_paths_empresa(ruc, nombre_carpeta):
    base = os.path.abspath(f"downloaded_files/{nombre_carpeta}")
    
    return {
        "facturas": os.path.join(base, f"{ruc}_Recibidos.txt"),
        "facturas_renamed": os.path.join(base, f"{ruc}_Recibidos_Factura.txt"),
        "nc_renamed": os.path.join(base, f"{ruc}_Recibidos_NC.txt"),
        "retencion_renamed": os.path.join(base, f"{ruc}_Recibidos_Comprobante_Retencion.txt")
    }

# ==================== FUNCIONES AUXILIARES ====================
def configurar_descargas(sb, carpeta):
    os.makedirs(carpeta, exist_ok=True)
    sb.driver.execute_cdp_cmd("Page.setDownloadBehavior", {
        "behavior": "allow",
        "downloadPath": os.path.abspath(carpeta)
    })
    return carpeta

def login_sri(sb, empresa):
    print(f"\n🔑 Iniciando sesión para {empresa['ruc']}...")
    sb.type("input[name='usuario']", empresa['ruc'])
    sb.type("input[name='ciAdicional']", empresa['identificacion'])
    sb.type("input[name='password']", empresa['password'])
    sb.click("#kc-login")

def procesar_empresa(sb, nombre_empresa):
    empresa = EMPRESAS[nombre_empresa]
    paths = get_paths_empresa(empresa["ruc"], empresa["nombre_carpeta"])
    carpeta = os.path.abspath(empresa["nombre_carpeta"])
    configurar_descargas(sb, carpeta)
    
    print(f"\n{'='*60}")
    print(f"Procesando empresa: {nombre_empresa} ({empresa['ruc']})")
    print(f"{'='*60}")

    # Login
    login_sri(sb, empresa)
    
    # Cerrar dialog si aparece
    try:
        if sb.is_element_visible("#mat-dialog-0", timeout=5):
            sb.click('//*[@id="sri-menu"]')
            print("Dialog cerrado")
    except:
        pass

    # Ir a Comprobantes Recibidos
    # time.sleep(10)  # Espera para que el menú cargue
    # sb.click('a:contains("Comprobantes electrónicos recibidos")')
    # sb.wait_for_text("Comprobantes electrónicos recibidos", timeout=20)
    # sb.wait_for_element('//span[text()="Comprobantes electrónicos recibidos"]', timeout=20)
    sb.execute_script("""
        var links = document.querySelectorAll('a');
        for (var link of links) {
            if (link.innerText.includes('Comprobantes electrónicos recibidos')) {
                link.click();
                console.log('Click en menú realizado con JS');
                break;
            }
        }
    """)
    # sb.click('//span[text()="Comprobantes electrónicos recibidos"]/parent::a')
    # sb.wait_for_text("Comprobantes electrónicos recibidos", timeout=15)

    print("** INGRESO DE FILTROS COMPROBANTES ELECTRÓNICOS RECIBIDOS   ***")
    # Esperar que el select esté disponible
    time.sleep(2)
    # Obtener el valor seleccionado usando JavaScript
    timer()
    dia_actual = sb.execute_script("""
        return document.getElementById('frmPrincipal:dia').value;
    """)
    
    # Convertir a entero si es posible
    dia_actual_int = int(dia_actual) if dia_actual and dia_actual.isdigit() else None

    print(f"Día actual: {dia_actual_int}")
    if dia_actual_int==1:
        print("CAMBIAR FILTRO DE MES")
       
        mes_actual_elem = sb.execute_script("""
            var select = document.getElementById('frmPrincipal:mes');
            return select ? select.value : null;
        """)
        mes_actual = int(mes_actual_elem) if mes_actual_elem and mes_actual_elem.isdigit() else None
        mes_anterior = mes_actual - 1
        if mes_anterior is not None:
            # Cambiar mes usando JavaScript sin return problemático
            sb.execute_script(f"""
                var select = document.getElementById('frmPrincipal:mes');
                if (select) {{
                    select.value = {mes_anterior};
                    ['change', 'input', 'blur'].forEach(function(ev) {{
                        select.dispatchEvent(new Event(ev, {{bubbles: true}}));
                    }});
                    console.log('Mes cambiado a: ' + {mes_anterior});
                }}
            """)
            
            print(f"✅ MES ANTERIOR seleccionado vía JS: {mes_anterior}")
            time.sleep(5)  # Espera importante
        else:
            print("No se pudo obtener el mes actual")
        # sb.select_option_by_value("#frmPrincipal:mes", str(mes_anterior)) #COMO PASO EL VALUE DE AQUI
        
        print(f"MES ANTERIOR seleccionado: {mes_anterior}")
        
        time.sleep(8)
    timer()
    fa = sb.execute_script("""
            var select = document.getElementById('frmPrincipal:dia');
            if (select) {
                select.value = '0';
                select.dispatchEvent(new Event('change', {bubbles: true}));
            }
        """)
    sb.click('button:contains("Consultar")')
    time.sleep(8)

    #frmPrincipal:tablaCompRecibidos
    print("Descargar facturas recibidos ✅")
    descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Facturas Recibidos")
    change_file_name_factura(paths["facturas"], paths["facturas_renamed"])
    # change_file_name_factura(BMI_FACTURAS, BMI_FACTURAS_CHANGED)

    #   ESCOJER NOTA DE CREDITO
    #frmPrincipal:cmbTipoComprobante
    nota_credito = sb.execute_script("""
            var select = document.getElementById('frmPrincipal:cmbTipoComprobante');
            if (select) {
                select.value = '3';
                select.dispatchEvent(new Event('change', {bubbles: true}));
            }
        """)
    sb.click('button:contains("Consultar")')

    time.sleep(3)
    descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Nota de Crédito")
    change_file_name_factura(paths["facturas"], paths["facturas_renamed"])
    # change_file_name_factura(BMI_FACTURAS, BMI_NC_CHANGED)
    time.sleep(5)

    #   CONOCER POSICIONES DE COMPROBANTES ELECTRÓNICOS
    # opciones = sb.execute_script("""
    #     var s = document.getElementById('frmPrincipal:cmbTipoComprobante');
    #     return Array.from(s.options).map(o => ({text: o.text.trim(), value: o.value}));
    # """)
    # print("Opciones disponibles:", opciones)

    #   ESCOJER COMPROBANTE DE RETENCION
    comprobante_retencion = sb.execute_script("""
            var select = document.getElementById('frmPrincipal:cmbTipoComprobante');
            if (select) {
                select.value = '6';
                select.dispatchEvent(new Event('change', {bubbles: true}));
            }
        """)
    sb.click('button:contains("Consultar")')
    time.sleep(3)
    descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Comprobante de Retención")
    sb.wait_for_element("body", timeout=10)
    change_file_name_factura(paths["facturas"], paths["facturas_renamed"])
    # change_file_name_factura(BMI_FACTURAS, BMI_COMPROBANTE_RETENCION_CHANGED)


# ==================== EJECUCIÓN PRINCIPAL ====================
with SB(browser="brave", uc=True, headless=False, incognito=True) as sb:
    sb.open(URL_SRI)
    sb.wait_for_element("body", timeout=10)

    # Procesar las empresas que desees
    for empresa in ["BMI", "IG", "ME"]:
        procesar_empresa(sb, empresa)
        time.sleep(10)  # Pausa entre empresas

# #*********************************BMI
# RUC_BMI="1791301692001"
# IDENTIFICACION_BMI="1720965175"
# PASSWORD_SRI_BMI="ConverseCLV2026*"
# #********************************
# #   FACTURA
# BMI_FACTURAS=os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos.txt")
# BMI_FACTURAS_CHANGED=os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_Factura.txt")

# #   NOTA DE CREDITO
# BMI_NC_CHANGED=os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_NC.txt")

# #   COMPROBANTE DE RETENCION
# BMI_COMPROBANTE_RETENCION_CHANGED=os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_Comprobante_Retencion.txt")

# #* IGUALAS
# RUC_IG="1791927559001"
# IDENTIFICACION_IG="1720965175"
# PASSWORD_SRI_IG="ConverseCLV2026*"


# #*MAS ECUADOR
# RUC_ME="0991433686001"
# IDENTIFICACION_ME="1720965175"
# PASSWORD_SRI_ME="ConverseCLV2026*"

# # =============== MODO RECOMENDADO (UC) ===============
# with SB(
#     browser="brave",           # ← Importante: especificar Brave
#     uc=True,                   # Modo Undetected (anti-detección)
#     headless=False,            # Pon True si no quieres ver la ventana
#     incognito=True,
#     ) as sb:

#     carpeta = os.path.abspath("downloaded_files/doc_bmi")
#     os.makedirs(carpeta, exist_ok=True)
    
#     # Configuración directa en el driver
#     sb.driver.execute_cdp_cmd("Page.setDownloadBehavior", {
#         "behavior": "allow",
#         "downloadPath": carpeta
#     })
#     # Abre una página
#     sb.open(URL_SRI)
    
#     # Configurar carpeta de descargas DESPUÉS de iniciar el navegador
#     # Espera a que cargue
#     sb.wait_for_element("body", timeout=10)
    
#     print("Título:", sb.get_title())
#     print("** INGRESO DE LOGIN   ***")
#     sb.wait_for_element("input[name='usuario']", timeout=10)

#     sb.type("input[name='usuario']", RUC_BMI)
#     sb.type("input[name='ciAdicional']", IDENTIFICACION_BMI)
#     sb.type("input[name='password']", PASSWORD_SRI_BMI)

#     sb.click("#kc-login", by="css selector")
#     try:
#         # Buscar el diálogo
#         dialog = sb.find_element("#mat-dialog-0")   # por ID (más simple)
#         if dialog.is_displayed():
#             print(f"DIALOG: {dialog}")
            
#             # Click en el botón del menú
#             menu_btn = sb.find_element('//*[@id="sri-menu"]')   # XPath
            
#             # Click humano (mejor que el normal)
#             sb.click(menu_btn)
#             # O con movimiento más natural:
#             # sb.slow_click(menu_btn)
            
#             print("Dialog cerrado ✅")
#     except Exception as e:
#         print("Sin dialog → continuando flujo normal")

#     # time.sleep(10)  
#     print("MENU")
#     sb.click('a:contains("Comprobantes electrónicos recibidos")')
#     sb.wait_for_text("Comprobantes electrónicos recibidos", timeout=15)

#     print("** INGRESO DE FILTROS COMPROBANTES ELECTRÓNICOS RECIBIDOS   ***")
#     # Esperar que el select esté disponible
#     time.sleep(2)
#     # Obtener el valor seleccionado usando JavaScript
#     timer()
#     dia_actual = sb.execute_script("""
#         return document.getElementById('frmPrincipal:dia').value;
#     """)
    
#     # Convertir a entero si es posible
#     dia_actual_int = int(dia_actual) if dia_actual and dia_actual.isdigit() else None

#     print(f"Día actual: {dia_actual_int}")
#     if dia_actual_int==1:
#         print("CAMBIAR FILTRO DE MES")
       
#         mes_actual_elem = sb.execute_script("""
#             var select = document.getElementById('frmPrincipal:mes');
#             return select ? select.value : null;
#         """)
#         mes_actual = int(mes_actual_elem) if mes_actual_elem and mes_actual_elem.isdigit() else None
#         mes_anterior = mes_actual - 1
#         if mes_anterior is not None:
#             # Cambiar mes usando JavaScript sin return problemático
#             sb.execute_script(f"""
#                 var select = document.getElementById('frmPrincipal:mes');
#                 if (select) {{
#                     select.value = {mes_anterior};
#                     ['change', 'input', 'blur'].forEach(function(ev) {{
#                         select.dispatchEvent(new Event(ev, {{bubbles: true}}));
#                     }});
#                     console.log('Mes cambiado a: ' + {mes_anterior});
#                 }}
#             """)
            
#             print(f"✅ MES ANTERIOR seleccionado vía JS: {mes_anterior}")
#             time.sleep(5)  # Espera importante
#         else:
#             print("No se pudo obtener el mes actual")
#         # sb.select_option_by_value("#frmPrincipal:mes", str(mes_anterior)) #COMO PASO EL VALUE DE AQUI
        
#         print(f"MES ANTERIOR seleccionado: {mes_anterior}")
        
#         time.sleep(8)
#     timer()
#     fa = sb.execute_script("""
#             var select = document.getElementById('frmPrincipal:dia');
#             if (select) {
#                 select.value = '0';
#                 select.dispatchEvent(new Event('change', {bubbles: true}));
#             }
#         """)
#     sb.click('button:contains("Consultar")')
#     time.sleep(8)

#     #frmPrincipal:tablaCompRecibidos
#     print("Descargar facturas recibidos ✅")
#     descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Facturas Recibidos")
#     change_file_name_factura(BMI_FACTURAS, BMI_FACTURAS_CHANGED)

#     #   ESCOJER NOTA DE CREDITO
#     #frmPrincipal:cmbTipoComprobante
#     nota_credito = sb.execute_script("""
#             var select = document.getElementById('frmPrincipal:cmbTipoComprobante');
#             if (select) {
#                 select.value = '3';
#                 select.dispatchEvent(new Event('change', {bubbles: true}));
#             }
#         """)
#     sb.click('button:contains("Consultar")')

#     time.sleep(3)
#     descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Nota de Crédito")
#     change_file_name_factura(BMI_FACTURAS, BMI_NC_CHANGED)
#     time.sleep(5)

#     #   CONOCER POSICIONES DE COMPROBANTES ELECTRÓNICOS
#     # opciones = sb.execute_script("""
#     #     var s = document.getElementById('frmPrincipal:cmbTipoComprobante');
#     #     return Array.from(s.options).map(o => ({text: o.text.trim(), value: o.value}));
#     # """)
#     # print("Opciones disponibles:", opciones)

#     #   ESCOJER COMPROBANTE DE RETENCION
#     comprobante_retencion = sb.execute_script("""
#             var select = document.getElementById('frmPrincipal:cmbTipoComprobante');
#             if (select) {
#                 select.value = '6';
#                 select.dispatchEvent(new Event('change', {bubbles: true}));
#             }
#         """)
#     sb.click('button:contains("Consultar")')
#     time.sleep(3)
#     descargar_archivo(sb, '.sri-descargar-solicitud-imagen', "Comprobante de Retención")
#     sb.wait_for_element("body", timeout=10)
#     change_file_name_factura(BMI_FACTURAS, BMI_COMPROBANTE_RETENCION_CHANGED)
    
#     # Guardar cookies o datos
#     # cookies = sb.get_cookies()
    