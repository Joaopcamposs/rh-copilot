from models import FuncionarioResumo


def buscar_dados_funcionario(nome: str) -> FuncionarioResumo:
    # todo: adicionar flag no empregado e verificar se ele tem a ia ativada
    nome = nome.lower()

    # Simulação de consulta a uma base real
    match nome:
        case "maria gerente":
            return FuncionarioResumo(
                nome="Maria Gerente",
                cargo="Gerente de Vendas",
                departamento="Vendas",
                horas_extras_mes=8.0,
                banco_horas=10.0,
                faltas_ano=0,
                atrasos_mes=0,
                ferias_vencidas=False,
                dias_ferias_disponiveis=15,
                ultimo_afastamento=None,
            )
        case "carlos rh":
            return FuncionarioResumo(
                nome="Carlos RH",
                cargo="Analista de RH",
                departamento="Recursos Humanos",
                horas_extras_mes=5.0,
                banco_horas=8.0,
                faltas_ano=1,
                atrasos_mes=0,
                ferias_vencidas=False,
                dias_ferias_disponiveis=18,
                ultimo_afastamento="2023-12-20",
            )
        case "joão silva":
            return FuncionarioResumo(
                nome="João Silva",
                cargo="Analista de RH",
                departamento="Recursos Humanos",
                horas_extras_mes=12.5,
                banco_horas=5.0,
                faltas_ano=2,
                atrasos_mes=1,
                ferias_vencidas=True,
                dias_ferias_disponiveis=20,
                ultimo_afastamento="2024-11-15",
                gestor="Maria Gerente",
            )
        case _:
            raise ValueError(f"Funcionário '{nome}' não encontrado")
