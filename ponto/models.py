from django.db import models

class Funcionario(models.Model):
    nome = models.CharField(max_length=100)
    matricula = models.CharField(max_length=20, unique=True)
    cargo = models.CharField(max_length=100)

    def __str__(self):
        return self.nome


class RegistroPonto(models.Model):
    funcionario = models.ForeignKey(Funcionario, on_delete=models.CASCADE)
    data_hora = models.DateTimeField(auto_now_add=True)
    tipo = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.funcionario.nome} - {self.tipo}"