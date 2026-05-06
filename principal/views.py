#import requests
#from django.shortcuts import render
#from django.http import JsonResponse
#
#def lista_pokemon(request):
#    # Añadimos ?select=*&limit=2000 al final de la URL
#    url = "https://sgwzqstpbipukaqcybbe.supabase.co/rest/v1/pokemon" 
#    api_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNnd3pxc3RwYmlwdWthcWN5YmJlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzgwMTg2MzEsImV4cCI6MjA5MzU5NDYzMX0.CkhnOrvyPp3pFWFv1Yp-7vviqJg0u7vo9gRs7uU2qjM" # Mantén tu key igual
#    
#    headers = {
#        "apikey": api_key,
#        "Authorization": f"Bearer {api_key}",
#    }
#
#    response = requests.get(url, headers=headers)
#    datos = response.json()
#    
#    # Debug para confirmar cuántos llegan realmente
#    print(f"Total recibidos: {len(datos)}")
#
#    return render(request, 'pokemon_list.html', {'pokemones': datos})

import requests
import random
from django.shortcuts import render
from django.http import JsonResponse

def pokemon_random(request):
    url = "https://sgwzqstpbipukaqcybbe.supabase.co/rest/v1/pokemon" 
    api_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNnd3pxc3RwYmlwdWthcWN5YmJlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzgwMTg2MzEsImV4cCI6MjA5MzU5NDYzMX0.CkhnOrvyPp3pFWFv1Yp-7vviqJg0u7vo9gRs7uU2qjM" # Mantén tu key igual
    headers = {
        "apikey": api_key,
        "Authorization": f"Bearer {api_key}",
    }

    # 2. Obtener los datos de la base de datos
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        return render(request, 'error.html', {'mensaje': 'Error al conectar con la base de datos.'})
    
    todos_los_pokes = response.json()

    # 3. Inicializar variables de juego
    resultado = None
    pokemon_elegido = None
    
    # Si no existe el contador de fallos en la sesión, lo creamos
    if 'fallos' not in request.session:
        request.session['fallos'] = 0

    # 4. Lógica cuando el usuario envía una respuesta (POST)
    if request.method == "POST":
        id_actual = request.POST.get("pokemon_id")
        intento = request.POST.get("intento", "").strip().lower()
        
        # Buscamos al mismo Pokémon que el usuario estaba viendo por su ID
        pokemon_elegido = next((p for p in todos_los_pokes if str(p['id']) == id_actual), None)
        
        if pokemon_elegido:
            nombre_real = pokemon_elegido['nombre']

            if intento == nombre_real.lower():
                # CASO: ACERTÓ
                resultado = f"¡Correcto! Es {nombre_real}"
                request.session['fallos'] = 0 # Reiniciamos para el próximo Pokémon
            else:
                # CASO: FALLÓ
                request.session['fallos'] += 1
                
                if request.session['fallos'] >= 5:
                    # Perdió todos los intentos: Revelamos el nombre
                    resultado = f"¡Perdiste! El Pokémon era: {nombre_real.upper()}"
                else:
                    resultado = "Incorrecto, ¡sigue intentándolo!"
        
        # Guardamos el cambio en la sesión de Django
        request.session.modified = True

    # 5. Lógica cuando entra por primera vez o quiere un nuevo Pokémon (GET)
    else:
        request.session['fallos'] = 0
        pokemon_elegido = random.choice(todos_los_pokes)

    # 6. Renderizar la página con los datos actuales
    return render(request, 'pokemon_random.html', {
        'pokemon': pokemon_elegido,
        'resultado': resultado,
        'fallos': request.session.get('fallos', 0)
    })

def index(request):
    """Vista para la página de inicio"""
    return render(request, 'index.html')

def sugerencias_pokemon(request):
    query = request.GET.get('term', '').lower()
    # Usamos la misma lógica de tu vista principal para tener la lista
    url = "https://sgwzqstpbipukaqcybbe.supabase.co/rest/v1/pokemon" 
    api_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNnd3pxc3RwYmlwdWthcWN5YmJlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzgwMTg2MzEsImV4cCI6MjA5MzU5NDYzMX0.CkhnOrvyPp3pFWFv1Yp-7vviqJg0u7vo9gRs7uU2qjM" # Mantén tu key igual
    headers = {"apikey": api_key, "Authorization": f"Bearer {api_key}"}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        todos = response.json()
        # Filtramos los nombres que empiecen con lo que el usuario escribió
        sugerencias = [p['nombre'] for p in todos if p['nombre'].lower().startswith(query)]
        return JsonResponse(sugerencias[:5], safe=False) # Retornamos solo las 5 mejores
    return JsonResponse([], safe=False)