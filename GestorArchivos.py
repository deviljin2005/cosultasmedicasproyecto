import json
import os

class GestorArchivos:
    def __init__(self, archivo):
        self.archivo = archivo
        if not os.path.exists(archivo):
            with open(archivo, 'w') as f:
                json.dump([], f)

    def cargar(self):
        with open(self.archivo, 'r') as f:
            return json.load(f)

    def guardar(self, data):
        with open(self.archivo, 'w') as f:
            json.dump(data, f, indent=4)