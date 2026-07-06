import time

def descargar_archivo(sb, selector, nombre="archivo"):
    """Función auxiliar para descargar de forma confiable"""
    try:
        print(f"Descargando: {nombre}")
        sb.click(selector)
        time.sleep(4)                    # Espera importante después de cada descarga
        print(f"✅ Descarga iniciada: {nombre}")
        return True
    except Exception as e:
        print(f"❌ Error al descargar {nombre}: {e}")
        return False
