from seleniumbase import SB
import time
import os
import sys
from selenium.webdriver.chrome.options import Options as ChromeOptions
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.change_names import change_file_name_factura
from utils.donwload_file import descargar_archivo
from utils.time_validation import timer
from dotenv import load_dotenv

load_dotenv()  # Cargar variables de entorno desde .env

#   FACTURA
BMI_FACTURAS=os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos.txt")
BMI_FACTURAS_CHANGED=os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_Factura.txt")

#   NOTA DE CREDITO
BMI_NC_CHANGED=os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_NC.txt")

#   COMPROBANTE DE RETENCION
BMI_COMPROBANTE_RETENCION_CHANGED=os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_Comprobante_Retencion.txt")

#* IGUALAS
RUC_IG="1791927559001"
IDENTIFICACION_IG="1720965175"
PASSWORD_SRI_IG="ConverseCLV2026*"

def main_ig():
# =============== MODO RECOMENDADO (UC) ===============
    with SB(
        browser="brave",           # ← Importante: especificar Brave
        uc=True,                   # Modo Undetected (anti-detección)
        headless=False,            # Pon True si no quieres ver la ventana
        incognito=True,
        ) as sb:

        carpeta = os.path.abspath("downloaded_files/doc_ig")
        os.makedirs(carpeta, exist_ok=True)
        
        # Configuración directa en el driver
        sb.driver.execute_cdp_cmd("Page.setDownloadBehavior", {
            "behavior": "allow",
            "downloadPath": carpeta
        })
        # Abre una página
        sb.open(os.getenv("URL_SRI"))
        
        # Configurar carpeta de descargas DESPUÉS de iniciar el navegador
        # Espera a que cargue
        sb.wait_for_element("body", timeout=10)
        
        print("Título:", sb.get_title())
        print("** INGRESO DE LOGIN   ***")
        sb.wait_for_element("input[name='usuario']", timeout=10)

        sb.type("input[name='usuario']", os.getenv("RUC_IG"))
        sb.type("input[name='ciAdicional']", os.getenv("IDENTIFICACION_IG"))
        sb.type("input[name='password']", os.getenv("PASSWORD_SRI_IG"))

        sb.click("#kc-login", by="css selector")
        try:
            # Buscar el diálogo
            dialog = sb.find_element("#mat-dialog-0")   # por ID (más simple)
            if dialog.is_displayed():
                print(f"DIALOG: {dialog}")
                
                # Click en el botón del menú
                menu_btn = sb.find_element('//*[@id="sri-menu"]')   # XPath
                
                # Click humano (mejor que el normal)
                sb.click(menu_btn)
                # O con movimiento más natural:
                # sb.slow_click(menu_btn)
                
                print("Dialog cerrado ✅")
        except Exception as e:
            print("Sin dialog → continuando flujo normal")

        # time.sleep(10)  
        print("MENU")
        sb.click('a:contains("Comprobantes electrónicos recibidos")')
        sb.wait_for_text("Comprobantes electrónicos recibidos", timeout=30)

        print("** INGRESO DE FILTROS COMPROBANTES ELECTRÓNICOS RECIBIDOS   ***")
        # Esperar que el select esté disponible
        time.sleep(15)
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
        change_file_name_factura(BMI_FACTURAS, BMI_FACTURAS_CHANGED)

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
        change_file_name_factura(BMI_FACTURAS, BMI_NC_CHANGED)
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
        change_file_name_factura(BMI_FACTURAS, BMI_COMPROBANTE_RETENCION_CHANGED)
    
        # Guardar cookies o datos
        # cookies = sb.get_cookies()
    