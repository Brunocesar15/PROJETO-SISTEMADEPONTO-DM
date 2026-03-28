from django.shortcuts import render, redirect, get_object_or_404
from .models import Funcionario, RegistroPonto
from django.http import HttpResponse
import openpyxl
from django.utils import timezone
from django.contrib import messages
from datetime import time, timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Sum

# --- PÁGINA INICIAL ---
def home(request):
    return render(request, "home.html")

# --- REGISTRO DE PONTO (ACESSO LIVRE) ---
def bater_ponto(request):
    funcionarios = Funcionario.objects.all().order_by('nome')
    funcionario_confirmado = None 
    hora_registro_str = None
    
    if request.method == "POST":
        funcionario_id = request.POST.get("funcionario")
        cpf_digitado = request.POST.get("cpf_confirmacao")
        
        funcionario = get_object_or_404(Funcionario, id=funcionario_id)

        if cpf_digitado:
            cpf_limpo = cpf_digitado.replace(".", "").replace("-", "")
            if funcionario.cpf != cpf_limpo:
                messages.error(request, f"CPF incorreto para o funcionário {funcionario.nome}!")
                return redirect('bater_ponto')
        else:
            messages.error(request, "O CPF é obrigatório!")
            return redirect('bater_ponto')

        agora = timezone.localtime(timezone.now())
        hoje = agora.date()
        hora_atual = agora.time()

        ponto, criado = RegistroPonto.objects.get_or_create(
            funcionario=funcionario, 
            data=hoje
        )

        if not ponto.entrada:
            ponto.entrada = hora_atual
            messages.success(request, f"Entrada de {funcionario.nome} registrada!")
        elif not ponto.saida:
            ponto.saida = hora_atual
            messages.success(request, f"Saída de {funcionario.nome} registrada!")
        else:
            messages.warning(request, "Este funcionário já registrou entrada e saída hoje.")
        
        ponto.save()
        
        # Só calcula as horas se tiver entrada e saída
        if ponto.entrada and ponto.saida:
            ponto.calcular_horas()
        
        funcionario_confirmado = funcionario
        hora_registro_str = hora_atual.strftime('%H:%M')

    return render(request, "bater_ponto.html", {
        "funcionarios": funcionarios,
        "funcionario_confirmado": funcionario_confirmado,
        "hora_registro": hora_registro_str
    })

# --- DASHBOARD (EXIGE LOGIN) ---
@login_required
def dashboard(request):
    # Captura filtros do GET
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')
    func_id = request.GET.get('funcionario')

    registros = RegistroPonto.objects.all().order_by('-data', '-entrada')

    # Aplicação dos Filtros
    if data_inicio and data_fim:
        registros = registros.filter(data__range=[data_inicio, data_fim])
    if func_id:
        registros = registros.filter(funcionario_id=func_id)

    # Estatísticas
    funcionarios_lista = Funcionario.objects.all().order_by('nome')
    total_registros = registros.count()
    limite_entrada = time(8, 0)
    
    # Soma do banco de horas do período/filtro selecionado
    soma_banco = registros.aggregate(Sum('banco_horas'))['banco_horas__sum'] or 0
    
    # Formatação da soma para o Card
    horas_totais = int(abs(soma_banco))
    minutos_totais = int((abs(soma_banco) * 60) % 60)
    sinal = "-" if soma_banco < 0 else "+"
    banco_formatado = f"{sinal}{horas_totais:02d}:{minutos_totais:02d}"

    context = {
        "funcionarios_lista": funcionarios_lista,
        "registros": registros,
        "registros_total": total_registros,
        "atrasos": registros.filter(entrada__gt=limite_entrada).count(),
        "banco": banco_formatado,
        "horario_limite_entrada": limite_entrada,
        "funcionarios": funcionarios_lista.count(), # Total de funcionários cadastrados
    }
    return render(request, "dashboard.html", context)

# --- EXPORTAR EXCEL (EXIGE LOGIN) ---
@login_required
def exportar_excel(request):
    # Captura os mesmos filtros da Dashboard
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')
    func_id = request.GET.get('funcionario')

    registros = RegistroPonto.objects.all().order_by('data', 'funcionario__nome')

    if data_inicio and data_fim:
        registros = registros.filter(data__range=[data_inicio, data_fim])
    if func_id:
        registros = registros.filter(funcionario_id=func_id)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Relatório de Ponto"
    
    ws.append(["Funcionário", "Data", "Entrada", "Saída", "Horas Trabalhadas (Dec)", "Saldo do Dia"])

    for r in registros:
        saldo_str = r.formatar_banco() if r.saida else "00:00"
        ws.append([
            r.funcionario.nome,
            r.data.strftime('%d/%m/%Y') if r.data else "",
            r.entrada.strftime('%H:%M') if r.entrada else "--:--",
            r.saida.strftime('%H:%M') if r.saida else "--:--",
            round(r.horas_trabalhadas, 2),
            saldo_str
        ])

    response = HttpResponse(content_type="application/ms-excel")
    response["Content-Disposition"] = 'attachment; filename="relatorio_mensal.xlsx"'
    wb.save(response)
    return response