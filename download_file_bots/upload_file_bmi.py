from seleniumbase import SB
import time
import random
import os
from dotenv import load_dotenv

load_dotenv()

# ==================== CONFIGURACIÓN ====================
carpeta_descargada = r"F:\Bots\Bot_BMI_actualizado\sri_captcha\downloaded_files\doc_bmi"

def subir_archivos_uno_por_uno(sb, carpeta_archivos):
    print(f"Buscando archivos en: {carpeta_archivos}")
    
    if not os.path.exists(carpeta_archivos):
        print("❌ La carpeta NO existe!")
        return

    archivos = [f for f in os.listdir(carpeta_archivos) 
                if f.lower().endswith(('.txt'))]
    
    print(f"Se encontraron {len(archivos)} archivos: {archivos}\n")

    for i, archivo in enumerate(archivos, 1):
        ruta_completa = os.path.join(carpeta_archivos, archivo)
        
        print(f"[{i}/{len(archivos)}] Subiendo: {archivo}")
        
        try:
            # Seleccionar archivo
            sb.wait_for_element("#cpCol1_fuArchivo", timeout=15)
            elemento = sb.find_element("#cpCol1_fuArchivo")
            elemento.send_keys(ruta_completa)
            
            print("   → Archivo seleccionado")
            time.sleep(3)

            # Click en botón Aceptar (Guardar)
            sb.click("#cpCol1_btnAceptar")
            print("   → Click en 'Aceptar' realizado")

            # Esperas después de subir
            time.sleep(17)
            sb.wait_for_element("body", timeout=35)

            # Verificar éxito
            success = False
            mensajes = ["exitosamente", "correctamente", "cargado", "procesado", "aceptado"]
            
            for msg in mensajes:
                if sb.is_text_visible(msg):
                    success = True
                    print(f"   → Mensaje detectado: '{msg}'")
                    break

            if success:
                print(f"✅ {archivo} subido correctamente")
            else:
                print(f"⚠️ {archivo} procesado (verificar resultado manualmente)")

            # Pausa entre archivos
            if i < len(archivos):
                time.sleep(random.uniform(8, 18))
                
        except Exception as e:
            print(f"❌ Error subiendo {archivo}: {e}")
            time.sleep(10)
            continue

    print("\n🎉 Proceso de subida finalizado.")


# ==================== FUNCIÓN PRINCIPAL ====================
def upload_file_bmi():
    with SB(
        browser="brave",
        uc=True,
        headless=False,
        incognito=True,
    ) as sb:

        # Usar la carpeta correcta
        carpeta = carpeta_descargada
        os.makedirs(carpeta, exist_ok=True)
        
        sb.driver.execute_cdp_cmd("Page.setDownloadBehavior", {
            "behavior": "allow",
            "downloadPath": carpeta
        })

        sb.open(os.getenv("URL_PORTAL_IFACTURA"))
        sb.wait_for_element("body", timeout=10)

        print("Título:", sb.get_title())

        # Login
        print("** INGRESO DE LOGIN **")
        sb.wait_for_element("input[name='UserName']", timeout=10)
        sb.type("input[name='UserName']", os.getenv("USERNAME_BMI"))
        sb.type("input[name='Password']", os.getenv("PASSWORD_BMI"))
        sb.click("#btnAcceder")
        
        time.sleep(6)

        # Ir a Carga de Documentos
        print("Accediendo a Carga Documentos Recibidos...")
        sb.uc_click("#Menu1_tvMenut2")

        # Subir archivos
        print("** INICIANDO SUBIDA DE ARCHIVOS **")
        subir_archivos_uno_por_uno(sb, carpeta)


if __name__ == "__main__":
    print("Iniciando ejecución de bots...")
    upload_file_bmi()