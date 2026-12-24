import subprocess

message = input("Название коммита: ")

if not message.strip():
    print("Название коммита не может быть пустым!")
    exit()

commands = [
    ["git", "add", "."],
    ["git", "commit", "-m", message],
    ["git", "push", "origin", "main"],
    ["git", "push", "--force", "sourcecraaft", "main:dankar"]
]

for command in commands:
    result = subprocess.run(command)

    if result.returncode != 0:
        print(f"Ошибка выполнения: {' '.join(command)}")
        exit(result.returncode)

print("Все изменения успешно отправлены!")
