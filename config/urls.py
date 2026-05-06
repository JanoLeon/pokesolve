from django.contrib import admin
from django.urls import path
from principal.views import pokemon_random, index, sugerencias_pokemon

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'), # Página principal
    path('pokemon/', pokemon_random, name='pokemon_random'), # Página para mostrar un Pokémon aleatorio
    path('sugerencias/', sugerencias_pokemon, name='sugerencias_pokemon'),
]