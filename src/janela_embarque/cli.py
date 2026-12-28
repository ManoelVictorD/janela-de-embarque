"""CLI do janela-de-embarque: aeroportos, janela, metodologia e servidor."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, time

from .core.dados import aeroportos, metadados
from .core.janela import EntradaInvalida, calcular_janela, metodologia


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="janela-de-embarque",
        description="Hora recomendada de chegada ao aeroporto (pico, chuva, horário).",
    )
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("aeroportos", help="lista os aeroportos da base embarcada")
    sub.add_parser("metodologia", help="modelo, fonte e versão dos dados")
    p_janela = sub.add_parser("janela", help="calcula a janela de um voo")
    p_janela.add_argument("--aeroporto", required=True, help="código IATA (ex.: BSB)")
    p_janela.add_argument("--data", required=True, help="data do voo AAAA-MM-DD")
    p_janela.add_argument("--hora-voo", required=True, help="hora do voo HH:MM")
    p_janela.add_argument("--tipo", default="domestico", choices=["domestico", "internacional"])
    p_janela.add_argument("--chuva-mm", type=float, default=0.0)
    p_janela.add_argument("--trajeto-min", type=int, default=None)
    p_janela.add_argument("--bagagem-despachada", action="store_true")
    p_janela.add_argument("--sem-checkin-online", action="store_true")
    p_janela.add_argument("--mobilidade-reduzida", action="store_true")
    p_janela.add_argument("--json", action="store_true", help="saída em JSON")
    p_srv = sub.add_parser("servidor", help="sobe a API HTTP")
    p_srv.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.comando == "aeroportos":
        meta = metadados()
        print(f"Base embarcada {meta['versao_dados']} ({meta['atualizado_em']})")
        for item in aeroportos():
            print(f"{item['iata']}  {item['cidade']}/{item['uf']}  {item['nome']}")
        return 0
    if args.comando == "metodologia":
        print(json.dumps(metodologia(), ensure_ascii=False, indent=2))
        return 0
    if args.comando == "janela":
        try:
            hora, minuto = args.hora_voo.split(":")
            resultado = calcular_janela(
                aeroporto=args.aeroporto,
                dia=date.fromisoformat(args.data),
                hora_voo=time(int(hora), int(minuto)),
                tipo=args.tipo,
                chuva_mm=args.chuva_mm,
                trajeto_min=args.trajeto_min,
                bagagem_despachada=args.bagagem_despachada,
                checkin_online=not args.sem_checkin_online,
                mobilidade_reduzida=args.mobilidade_reduzida,
            )
        except (ValueError, EntradaInvalida) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        else:
            aero = resultado["aeroporto"]
            print(
                f"{aero['iata']} {aero['cidade']} — voo "
                f"{resultado['voo']['data']} {resultado['voo']['hora']} "
                f"({resultado['pico_do_dia']['rotulo']})"
            )
            print(
                f"Chegar ao aeroporto até {resultado['chegar_ao_aeroporto_ate']} "
                f"({resultado['antecedencia_recomendada_min']} min de antecedência)"
            )
            print(f"Sair de casa até {resultado['sair_de_casa_ate']}")
            for item in resultado["decomposicao_antecedencia"]:
                if item["minutos"]:
                    print(f"  +{item['minutos']:>3} min  {item['item']}")
            print(resultado["aviso"])
        return 0
    if args.comando == "servidor":
        import uvicorn

        from .encerramento import opcoes_servidor

        try:
            opcoes = opcoes_servidor(args.porta)
        except ValueError as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        uvicorn.run(**opcoes)
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
