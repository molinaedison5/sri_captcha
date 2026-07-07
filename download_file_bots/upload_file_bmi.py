from seleniumbase import SB
import time
import random
import os
import sys
from dotenv import load_dotenv
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.delete_files import _eliminar_archivo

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

    mensajes = ["exitosamente", "correctamente", "cargado", "procesado", "aceptado"]
    errores = ["error", "no permitido", "inválido", "rechazado", "excede"]

    sb.wait_for_ready_state_complete()
    time.sleep(5)
    for i, archivo in enumerate(archivos, 1):
        # Ruta absoluta y normalizada, evita problemas con \ mal formateados
        ruta_completa = os.path.abspath(os.path.join(carpeta_archivos, archivo))

        print(f"[{i}/{len(archivos)}] Subiendo: {archivo}")
        print(f"   → Ruta completa: {ruta_completa}")

        try:
            # Esperar a que el input exista en el DOM
            # sb.wait_for_element("#cpCol1_fuArchivo", timeout=15)
            # Antes de choose_file
            id_antes = sb.execute_script(
                "return document.querySelector('#cpCol1_fuArchivo').outerHTML;"
            )
            sb.wait_for_element_clickable("#cpCol1_fuArchivo", timeout=15)

            # choose_file maneja mejor inputs ocultos/estilizados que send_keys directo
            sb.choose_file("#cpCol1_fuArchivo", ruta_completa)
            print("   → Archivo seleccionado (choose_file)")

            # Después de choose_file
            id_despues = sb.execute_script(
                "return document.querySelector('#cpCol1_fuArchivo').outerHTML;"
            )

            print("¿Mismo nodo?:", id_antes == id_despues)

            # Diagnóstico: confirmar que el input realmente recibió la ruta
            valor_input = sb.execute_script(
                "return document.querySelector('#cpCol1_fuArchivo').value;"
            )
            print(f"   → Valor actual del input tras choose_file: '{valor_input}'")

            if not valor_input:
                print("   ⚠️ El input sigue vacío, forzando evento change manualmente...")

            sb.execute_script("""
                var input = document.querySelector('#cpCol1_fuArchivo');
                var event = new Event('change', { bubbles: true });
                input.dispatchEvent(event);
                var event2 = new Event('input', { bubbles: true });
                input.dispatchEvent(event2);
            """)

            time.sleep(2)

            # Click en botón Aceptar (Guardar)
            sb.click("#cpCol1_btnAceptar")
            print("   → Click en 'Aceptar' realizado")

            success = False
            error_detectado = None

            # Intentar capturar un alert nativo de JS (si el portal usa alert())
            try:
                sb.wait_for_alert_present(timeout=6)
                texto_alerta = sb.switch_to_alert().text.lower()
                print(f"   → Alerta detectada: {texto_alerta}")
                sb.accept_alert()

                if any(m in texto_alerta for m in errores):
                    error_detectado = texto_alerta
                elif any(m in texto_alerta for m in mensajes):
                    success = True

            except Exception:
                # No hubo alert nativo: esperar postback y revisar el DOM
                sb.wait_for_ready_state_complete()
                time.sleep(15)  # margen para que el portal procese/actualice

                for msg in errores:
                    if sb.is_text_visible(msg):
                        error_detectado = msg
                        break

                if not error_detectado:
                    for msg in mensajes:
                        if sb.is_text_visible(msg):
                            success = True
                            print(f"   → Mensaje detectado: '{msg}'")
                            break

            if success:
                print(f"✅ {archivo} subido correctamente")
                _eliminar_archivo(ruta_completa)
            elif error_detectado:
                print(f"❌ {archivo} falló: '{error_detectado}' detectado")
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
def main_upload_file_bmi():
    with SB(
        browser="brave",
        uc=True,
        headless=True, #   TRUE PARA NO VISIBLE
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


# if __name__ == "__main__":
#     print("Iniciando ejecución de bots...")
#     main_upload_file_bmi()