from django.db import models
from datetime import datetime, date, timedelta # Adicionado timedelta

class Funcionario(models.Model):
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=11, unique=True)
    cargo = models.CharField(max_length=100)
    foto = models.ImageField(upload_to="funcionarios")

    def __str__(self):
        return self.nome

class RegistroPonto(models.Model):
    funcionario = models.ForeignKey(Funcionario, on_delete=models.CASCADE)
    data = models.DateField(auto_now_add=True)
    entrada = models.TimeField(null=True, blank=True)
    saida = models.TimeField(null=True, blank=True)
    
    # Mudamos para FloatField para armazenar a quantidade de horas (ex: 8.5 horas)
    horas_trabalhadas = models.FloatField(default=0)
    banco_horas = models.FloatField(default=0) 
    atraso = models.IntegerField(default=0)

    # Dentro da class RegistroPonto:
    def formatar_banco(self):
        # Transforma o número decimal (ex: 1.5) em horas e minutos
        horas = int(abs(self.banco_horas))
        minutos = int((abs(self.banco_horas) * 60) % 60)
        sinal = "-" if self.banco_horas < 0 else "+"
        return f"{sinal}{horas:02d}:{minutos:02d}"

    def calcular_horas(self):
        if self.entrada and self.saida:
            # 1. Converte para datetime para fazer cálculos
            ent = datetime.combine(self.data, self.entrada)
            sai = datetime.combine(self.data, self.saida)
            diferenca = sai - ent
            
            # 2. Configurações da Empresa
            # Almoço de 2 horas apenas de Seg a Sex
            intervalo = timedelta(hours=2)
            meta_seg_sex = timedelta(hours=8)
            meta_sabado = timedelta(hours=4)

            # 3. Lógica por dia da semana
            if self.data.weekday() < 5: # Segunda a Sexta
                # Subtrai 2h de almoço
                total_dia = diferenca - intervalo if diferenca > intervalo else timedelta(0)
                saldo = total_dia - meta_seg_sex
            else: # Sábado
                # Sábado geralmente não desconta 2h de almoço, então calculamos direto
                total_dia = diferenca
                saldo = total_dia - meta_sabado

            # 4. Converte timedelta para número decimal (Float) para salvar no banco
            # Exemplo: 8 horas e 30 minutos vira 8.5
            self.horas_trabalhadas = total_dia.total_seconds() / 3600
            self.banco_horas = saldo.total_seconds() / 3600
            
            self.save()

    def __str__(self):
        return f"{self.funcionario.nome} - {self.data}"