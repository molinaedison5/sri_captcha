
from BOTs import bot_bmi, bot_ig, bot_me


def execute_bots():

    print("EJECUTANDO BOT BMI")
    bot_bmi.main_bmi()  
    print("*"*20)
    print("EJECUTANDO BOT ME")
    bot_me.main_me()  
    print("*"*20)  
    print("EJECUTANDO BOT IG")
    bot_ig.main_ig()

if __name__ == "__main__":
    print("Iniciando ejecución de bots...")
    execute_bots()

    # carga_archivos()
