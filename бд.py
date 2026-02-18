import psycopg2

def connect_db():
    return psycopg2.connect(
        host="localhost",
        database="bot_registration",
        user="postgres",
        password="1105"
    )

def show_table_structure():
    conn = connect_db()
    cursor = conn.cursor()
    
    # Получаем все таблицы в текущей базе данных
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    tables = cursor.fetchall()
    
    for table in tables:
        print(f"Таблица: {table[0]}")
        cursor.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table[0]}'")
        columns = cursor.fetchall()
        for column in columns:
            print(f"  Столбец: {column[0]} - Тип: {column[1]}")
        print("-" * 30)
    
    cursor.close()
    conn.close()

show_table_structure()
