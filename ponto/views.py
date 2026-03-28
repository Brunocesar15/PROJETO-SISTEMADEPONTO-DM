from django.shortcuts import render
from .models import Funcionario, RegistroPonto

def dashboard(request):

    funcionarios = Funcionario.objects.count()
    registros = RegistroPonto.objects.all().order_by('-data_hora')
    registros_total = registros.count()

    atrasos = 0
    banco = 0

    context = {
        'funcionarios': funcionarios,
        'registros_total': registros_total,
        'atrasos': atrasos,
        'banco': banco,
        'registros': registros
    }

    return render(request,'dashboard.html',context)