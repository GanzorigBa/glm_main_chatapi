# main.py
import os
import json
import datetime
from openai import OpenAI
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt

# .env файлын тохиргоог ачаалах
load_dotenv()

# Клиент инициализацийг хийх
client = OpenAI(api_key=os.getenv("ZHIPU_API_KEY"), base_url="https://open.bigmodel.cn/api/paas/v4")

# Ярианы түүх
conversation_history = []

# Тохиргоонууд
config = {
    "model": "glm-4-flash",
    "temperature": 0.7,
    "max_tokens": 2000,
    "system_prompt": """Та мэргэжлийн, дэлгэрэнгүй хариулт өгөхөөр анхаарна уу. Дараах зааврыг баримтална уу:
1. Хариултаа Монгол хэлээр өгнө үү
2. Мэргэжлийн зөвлөх операторын талаар дэлгэрэнгүй тайлбарлана уу
3. Хариултаа алхам алхамаар, тодорхой дараалалтайгаар бичнэ үү
4. Заавар зөвлөгөөг илүү нарийн, практик жишээтэйгээр өгнө үү
5. Хэрэв боломжтой бол диаграм, жишээ код, эсвэл тоон өгөгдөл ашиглана уу""",
}

# Rich консол
console = Console()


def get_ai_response(prompt, model=None, temperature=None, max_tokens=None, system_prompt=None):
    """
    BigModel API-с хариулт авах функц

    Args:
        prompt (str): Хэрэглэгчийн асуулт
        model (str): Ашиглах моделийн нэр
        temperature (float): Тогтвортой байдал (0.0-1.0)
        max_tokens (int): Хариултын хамгийн их урт
        system_prompt (str): Системийн урьдчилсан анхааруулга

    Returns:
        str: AI-ын хариулт
    """
    # Тохиргоог ашиглах
    if model is None:
        model = config["model"]
    if temperature is None:
        temperature = config["temperature"]
    if max_tokens is None:
        max_tokens = config["max_tokens"]
    if system_prompt is None:
        system_prompt = config["system_prompt"]

    try:
        # Ярианы түүхтэй хамт мэссэжүүдийг бэлтгэх
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": prompt})

        # API руу хүсэлт илгээх
        response = client.chat.completions.create(
            model=model, messages=messages, temperature=temperature, max_tokens=max_tokens
        )

        # Хариултыг буцаах
        return response.choices[0].message.content
    except Exception as e:
        return f"Алдаа гарлаа: {str(e)}"


def add_to_history(prompt, response):
    """
    Ярианы түүх рүү асуулт болон хариултыг нэмэх

    Args:
        prompt (str): Хэрэглэгчийн асуулт
        response (str): AI-ын хариулт
    """
    conversation_history.append({"role": "user", "content": prompt})
    conversation_history.append({"role": "assistant", "content": response})


def save_to_file(response, filename=None):
    """
    Хариултыг файл руу хадгалах

    Args:
        response (str): Хадгалах хариулт
        filename (str): Файлын нэр (өгөөгүй бол үүсгэнэ)
    """
    if filename is None:
        # Огноогоор файлын нэр үүсгэх
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ai_response_{timestamp}.txt"

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(response)
        console.print(f"[green]✓[/green] Хариулт '{filename}' файлд хадгалагдлаа")
    except Exception as e:
        console.print(f"[red]✗[/red] Файлд хадгалахад алдаа гарлаа: {str(e)}")


def format_output(response):
    """
    Хариултыг форматалж хэвлэх

    Args:
        response (str): Хэвлэх хариулт
    """
    # Markdown форматтай хэвлэх
    md = Markdown(response)
    console.print(Panel(md, title="AI Хариулт", border_style="blue"))

    # Энгийн текст хэлбэрээр мөн хэвлэх
    console.print("=" * 50)
    console.print("AI Хариулт:")
    console.print("=" * 50)
    console.print(Text(response))
    console.print("=" * 50)


def clear_screen():
    """
    Дэлгэцийг цэвэрлэх
    """
    os.system("cls" if os.name == "nt" else "clear")


def print_menu():
    """
    Цэсийг хэвлэх
    """
    menu = """
    [bold cyan]BigModel AI Chat[/bold cyan]
    =======================
    1. Шинэ асуулт асуух
    2. Ярианы түүх харах
    3. Ярианы түүх цэвэрлэх
    4. Тохиргоо өөрчлөх
    5. Урьдчилсан анхааруулга өөрчлөх
    6. Гарах
    =======================
    """
    console.print(Panel(menu, title="Үндсэн цэс", border_style="green"))


def print_settings():
    """
    Тохиргоог хэвлэх
    """
    settings = f"""
    Одоогийн тохиргоо:
    - Модель: {config['model']}
    - Temperature: {config['temperature']}
    - Max Tokens: {config['max_tokens']}
    - Ярианы түүх: {len(conversation_history)} мэссэж
    """
    console.print(Panel(settings, title="Тохиргоо", border_style="yellow"))


def print_system_prompt():
    """
    Урьдчилсан анхааруулгыг хэвлэх
    """
    console.print(Panel(config["system_prompt"], title="Урьдчилсан анхааруулга", border_style="magenta"))


def edit_system_prompt():
    """
    Урьдчилсан анхааруулгыг засварлах
    """
    clear_screen()
    console.print("[bold blue]Урьдчилсан анхааруулга засварлах[/bold blue]")
    print_system_prompt()

    # Засварлах эсэхийг асуух
    edit_choice = Prompt.ask("Урьдчилсан анхааруулгыг засварлах уу?", choices=["y", "n"], default="n")

    if edit_choice == "y":
        # Шинэ урьдчилсан анхааруулга авах
        console.print("[yellow]Шинэ урьдчилсан анхааруулгаа оруулна уу (Ctrl+Z дарж дуусгана уу):[/yellow]")
        lines = []
        while True:
            try:
                line = input()
                lines.append(line)
            except EOFError:
                break

        # Шинэ урьдчилсан анхааруулгыг тохируулах
        new_prompt = "\n".join(lines)
        if new_prompt.strip():
            config["system_prompt"] = new_prompt
            console.print("[green]Урьдчилсан анхааруулга амжилттай шинэчлэгдлээ![/green]")
        else:
            console.print("[red]Урьдчилсан анхааруулга хоосон байна![/red]")

    input("\nEnter дарж буцах...")


def edit_settings():
    """
    Тохиргоог засварлах
    """
    clear_screen()
    console.print("[bold blue]Тохиргоо засварлах[/bold blue]")
    print_settings()

    # Temperature өөрчлөх
    temp_choice = Prompt.ask(f"Temperature өөрчлөх (одоо: {config['temperature']})", choices=["y", "n"], default="n")
    if temp_choice == "y":
        try:
            new_temp = float(Prompt.ask("Шинэ утга (0.0-1.0)"))
            if 0.0 <= new_temp <= 1.0:
                config["temperature"] = new_temp
                console.print(f"[green]Temperature амжилттай өөрчлөгдлөө: {new_temp}[/green]")
            else:
                console.print("[red]Temperature 0.0-1.0 хооронд байх ёстой![/red]")
        except ValueError:
            console.print("[red]Буруу утга оруулсан![/red]")

    # Max Tokens өөрчлөх
    token_choice = Prompt.ask(f"Max Tokens өөрчлөх (одоо: {config['max_tokens']})", choices=["y", "n"], default="n")
    if token_choice == "y":
        try:
            new_tokens = int(Prompt.ask("Шинэ утга (100-8000)"))
            if 100 <= new_tokens <= 8000:
                config["max_tokens"] = new_tokens
                console.print(f"[green]Max Tokens амжилттай өөрчлөгдлөө: {new_tokens}[/green]")
            else:
                console.print("[red]Max Tokens 100-8000 хооронд байх ёстой![/red]")
        except ValueError:
            console.print("[red]Буруу утга оруулсан![/red]")

    # Модель өөрчлөх
    model_choice = Prompt.ask(f"Модель өөрчлөх (одоо: {config['model']})", choices=["y", "n"], default="n")
    if model_choice == "y":
        new_model = Prompt.ask("Шинэ моделийн нэр", default="glm-4-flash")
        if new_model.strip():
            config["model"] = new_model
            console.print(f"[green]Модель амжилттай өөрчлөгдлөө: {new_model}[/green]")
        else:
            console.print("[red]Моделийн нэр хоосон байна![/red]")

    input("\nEnter дарж буцах...")


def main():
    """
    Үндсэн функц
    """
    # Эхлэлийн мэдэгдэл
    console.print("[bold green]BigModel AI Chat[/bold green] ажиллаж байна...")

    while True:
        print_menu()
        choice = Prompt.ask("Сонголтоо оруулна уу (1-6)", choices=["1", "2", "3", "4", "5", "6"], default="1")

        if choice == "1":
            # Шинэ асуулт асуух
            clear_screen()
            console.print("[bold blue]Шинэ асуулт[/bold blue]")
            user_prompt = Prompt.ask("Таны асуулт")

            if not user_prompt.strip():
                continue

            # Хариулт авах
            with console.status("[bold green]AI хариулт боловсруулж байна..."):
                ai_response = get_ai_response(user_prompt)

            # Ярианы түүх рүү нэмэх
            add_to_history(user_prompt, ai_response)

            # Форматалж хэвлэх
            format_output(ai_response)

            # Файл руу хадгалах эсэхийг асуух
            save_choice = Prompt.ask("\nХариултыг файл руу хадгалах уу?", choices=["y", "n"], default="n")
            if save_choice == "y":
                save_to_file(ai_response)

            input("\nEnter дарж үргэлжлүүлнэ үү...")

        elif choice == "2":
            # Ярианы түүх харах
            clear_screen()
            console.print("[bold blue]Ярианы түүх[/bold blue]")

            if not conversation_history:
                console.print("[yellow]Ярианы түүх хоосон байна[/yellow]")
            else:
                for i, msg in enumerate(conversation_history):
                    role = "Хэрэглэгч" if msg["role"] == "user" else "AI"
                    console.print(f"[bold]{role}:[/bold] {msg['content']}\n")

            input("\nEnter дарж буцах...")

        elif choice == "3":
            # Ярианы түүх цэвэрлэх
            clear_screen()
            confirm = Prompt.ask("Ярианы түүхийг цэвэрлэхдээ итгэлтэй байна уу?", choices=["y", "n"], default="n")
            if confirm == "y":
                conversation_history.clear()
                console.print("[green]Ярианы түүх амжилттай цэвэрлэгдлээ[/green]")
            input("\nEnter дарж буцах...")

        elif choice == "4":
            # Тохиргоо өөрчлөх
            edit_settings()

        elif choice == "5":
            # Урьдчилсан анхааруулга өөрчлөх
            edit_system_prompt()

        elif choice == "6":
            # Гарах
            console.print("[bold green]Баяртай! Дараа уулзаяттай![/bold green]")
            break

        clear_screen()


if __name__ == "__main__":
    main()
