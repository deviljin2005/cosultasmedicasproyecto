class Consulta:
    def __init__(self, id, paciente, fecha, motivo, medico):
        self.id = id
        self.paciente = paciente
        self.fecha = fecha
        self.motivo = motivo
        self.medico = medico

    def to_dict(self):
        return {
            "id": self.id,
            "paciente": self.paciente,
            "fecha": self.fecha,
            "motivo": self.motivo,
            "medico": self.medico
        }