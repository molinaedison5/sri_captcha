from camoufox.sync_api import Camoufox
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed


import os
import logging
import re


URL_PATH = "https://www.trancenter.com.ec/IFacturaEcuadorBMI/"

rutas_ig = {
    "IG_FACT":    os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_Factura.txt"),
    "IG_NC":      os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_NC.txt"),
    "IG_COMPRET": os.path.abspath(r"downloaded_files\doc_ig\1791927559001_Recibidos_Comprobante_Retencion.txt")
}

rutas_bmi = {
    "BMI_FACT":    os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_Factura.txt"),
    "BMI_NC":      os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_NC.txt"),
    "BMI_COMPRET": os.path.abspath(r"downloaded_files\doc_bmi\1791301692001_Recibidos_Comprobante_Retencion.txt")
}

rutas_me = {
    "ME_FACT":    Path(r"E:\\BOTs\Bot_BMI\DOC_ME\0991433686001_Recibidos.txt"),
    "ME_NC":      Path(r"E:\\BOTs\Bot_BMI\DOC_ME\0991433686001_Recibidos (1).txt"),
    "ME_COMPRET": Path(r"E:\\BOTs\Bot_BMI\DOC_ME\0991433686001_Recibidos (2).txt"),
}

USERNAME_BMI = "usrBotRecepcionBMI"
PASSWORD_BMI = "R^iy-O)HJ+/hIq"
USERNAME_IG  = "usrBotRecepcionIG"
PASSWORD_IG  = "YsW+8Rm$j5@v@O"
USERNAME_ME  = "usrBotRecepcionME"
PASSWORD_ME  = "Ae3Zx1+KzfFAve"


# ─── Helper reutilizable ──────────────────────────────────────────────────────
def _eliminar_archivo(ruta: Path):
    """Elimina un archivo con manejo de errores estándar."""
    try:
        os.remove(str(ruta))
        print(f"Archivo ELIMINADO correctamente: {ruta.name}")
    except PermissionError:
        print("No se pudo eliminar (archivo en uso o permisos insuficientes)")
    except FileNotFoundError:
        print("El archivo ya no existe (posiblemente eliminado antes)")
    except Exception as e:
        print(f"Error al eliminar el archivo: {e}")


def _subir_archivo(page, clave: str, ruta: Path):
    """Sube un archivo al input y hace clic en Aceptar. Elimina el archivo si tiene éxito."""
    try:
        page.wait_for_selector('input[type="file"]', timeout=2000)
        page.wait_for_timeout(30000)
        page.set_input_files('input[type="file"]', files=str(ruta))
        print(f"Archivo subido: {ruta.name}")
        page.wait_for_timeout(50000)
        # page.locator("#cpCol1_btnAceptar").click()
        page.locator("#cpCol1_btnCerrar").click()

        #   //*[@id="cpCol1_lblTotal"]
        #   //*[@id="cpCol1_lblExistentes"]
        # Espera hasta que el elemento tenga algún texto (no esté vacío)
        page.locator('#cpCol1_lblTotal').filter(has_text=re.compile(r'\S+')).wait_for(state='visible')
        _eliminar_archivo(ruta)
    except Exception as e:
        print(f"Error durante la subida de {clave}: {e}")
        print("→ NO se elimina el archivo para que puedas revisarlo")


def _login(page, username: str, password: str):
    """Realiza el login en la plataforma."""
    page.goto(URL_PATH)
    # page.wait_for_timeout(3000)
    print("Buscado selector para login")
    page.wait_for_selector('//*[@id="frmLogin"]/div[4]/div/div/table/tbody/tr[1]/td[1]/table/tbody/tr[1]/td')
    print(f"LOGIN — usuario: {username}")
    page.type("#UserName", username, delay=400)
    print("Selector encontrado")
    page.keyboard.press("Tab")
    page.type("#Password", password, delay=400)
    page.click('//*[@id="btnAcceder"]')
    #page.keyboard.press("Enter")
    #page.wait_for_timeout(5000)
    page.wait_for_selector('//*[@id="imgHome"]')
    page.get_by_role("link", name="Carga Documentos Recibidos", exact=True).click()


# ─── Funciones de cada bot ────────────────────────────────────────────────────
def subir_comprobantes_recibidos_ig():
    print("=" * 50)
    print("🟢 BOT IG — Iniciando")
    with Camoufox(window=(1366, 768), headless=True) as browser: #     True para no visualizar
        page = browser.new_page()
        try:

            _login(page, USERNAME_IG, PASSWORD_IG)

            print("BOT IG — Subiendo Facturas")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "IG_FACT", rutas_ig["IG_FACT"])
            

            print("BOT IG — Subiendo Notas de Crédito")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "IG_NC", rutas_ig["IG_NC"])
            

            print("BOT IG — Subiendo Comprobantes de Retención")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "IG_COMPRET", rutas_ig["IG_COMPRET"])
            

        except Exception as ex:
            print("Error de Bot IG durante ejecucion", ex)

        finally:
            try:
                page.close()
            except Exception:
                pass

    print("✅ BOT IG — Completado")


def subir_comprobantes_recibidos_bmi():
    print("=" * 50)
    print("🔵 BOT BMI — Iniciando")
    with Camoufox(window=(1366, 768), headless=True) as browser: #      True para no visualizar
        page = browser.new_page()
        try:

            _login(page, USERNAME_BMI, PASSWORD_BMI)

            print("BOT BMI — Subiendo Facturas")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "BMI_FACT", rutas_bmi["BMI_FACT"])

            print("BOT BMI — Subiendo Notas de Crédito")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "BMI_NC", rutas_bmi["BMI_NC"])

            print("BOT BMI — Subiendo Comprobantes de Retención")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "BMI_COMPRET", rutas_bmi["BMI_COMPRET"])
        except Exception as ex:
            print("Error de Bot BMI durante ejecucion", ex)

        finally:
            try:
                page.close()
            except Exception:
                pass
    print("✅ BOT BMI — Completado")


def subir_comprobantes_recibidos_me():
    print("=" * 50)
    print("🟡 BOT ME — Iniciando")
    with Camoufox(window=(1366, 768), headless=True) as browser:#       True para no visualizar
        page = browser.new_page()
        try:

            _login(page, USERNAME_ME, PASSWORD_ME)

            print("BOT ME — Subiendo Facturas")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "ME_FACT", rutas_me["ME_FACT"])

            print("BOT ME — Subiendo Notas de Crédito")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "ME_NC", rutas_me["ME_NC"])

            print("BOT ME — Subiendo Comprobantes de Retención")
            page.wait_for_timeout(2000)
            _subir_archivo(page, "ME_COMPRET", rutas_me["ME_COMPRET"])
        except Exception as ex:
            print("Error de Bot ME durante ejecucion", ex)

        finally:
            try:
                page.close()
            except Exception:
                pass
    print("✅ BOT ME — Completado")


# ─── Ejecución en paralelo ────────────────────────────────────────────────────
def ejecutar_bots_en_paralelo():
    bots = {
        "BOT_IG":  subir_comprobantes_recibidos_ig,
        "BOT_BMI": subir_comprobantes_recibidos_bmi,
        "BOT_ME":  subir_comprobantes_recibidos_me,
    }

    print("🚀 Iniciando ejecución paralela de los 3 bots")

    with ThreadPoolExecutor(max_workers=2) as executor:
        futuros = {
            executor.submit(fn): nombre
            for nombre, fn in bots.items()
        }

        for futuro in as_completed(futuros):
            nombre = futuros[futuro]
            try:
                futuro.result()
                print(f"✅ {nombre} — Finalizado correctamente")

            except Exception as e:
                print(f"❌ {nombre} — Error inesperado: {e}")

    print("🏁 Todos los bots han finalizado")
