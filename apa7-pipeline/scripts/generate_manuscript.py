#!/usr/bin/env python3
"""Gera o manuscrito Markdown APA 7 a partir do input + referências validadas.

Execução de dezembro de 2026: notificação de resultados infecciosos e
aconselhamento do doador. Não reutiliza os manuscritos de esquizofrenia,
de reações adversas (agosto/2026), de retenção de doadores (setembro/2026)
nem de ferro e hemoglobina (outubro/2026).
"""

from __future__ import annotations

from datetime import date
from typing import Any

DOI = {
    "charlton": "10.1111/trf.18441",
    "wong": "10.1111/trf.13106",
    "vo": "10.1111/trf.13381",
    "chaurasia": "10.1155/2014/412105",
    "kaur": "10.1016/j.transci.2013.05.005",
    "kotwal": "10.4103/0973-6247.150941",
    "delage": "10.1111/vox.12143",
    "gregoire": "10.1111/vox.12644",
    "baiao": "10.1111/tme.12095",
    "serrano": "10.1186/s12913-022-08103-1",
    "lopez": "10.1016/j.transci.2023.103650",
    "reynolds": "10.1111/tme.12891",
    "sangthang": "10.1016/j.tracli.2022.04.003",
    "bansal": "10.4103/ajts.ajts_75_19",
    "buccheri": "10.1016/j.bjid.2024.104480",
    "beckman": "10.1111/vox.70115",
    "dubey": "10.4103/ajts.ajts_174_24",
    "muller": "10.1111/vox.70191",
}


def _norm_doi(doi: str) -> str:
    return doi.strip().removeprefix("https://doi.org/").removeprefix("http://doi.org/").lower()


def _index(refs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    by_doi = {_norm_doi(r["doi"]): r for r in refs if r.get("located") and r.get("doi")}
    out: dict[str, dict[str, Any]] = {}
    for key, doi in DOI.items():
        ref = by_doi.get(_norm_doi(doi))
        if ref is None:
            raise KeyError(f"DOI não localizado para a chave {key}: {doi}")
        out[key] = ref
    return out


def _family(author_apa: str) -> str:
    fam = author_apa.split(",")[0].strip()
    for dash in ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2212"):
        fam = fam.replace(dash, "-")
    if fam:
        return fam[0].upper() + fam[1:]
    return fam


def intext(ref: dict[str, Any], kind: str = "p") -> str:
    """Citação APA 7: p=parentética, n=narrativa, y=ano."""
    authors = ref.get("authors") or ["Anonymous"]
    year = ref.get("year") or "n.d."
    n = len(authors)
    f0 = _family(authors[0])
    if n == 1:
        name_p = name_n = f0
    elif n == 2:
        f1 = _family(authors[1])
        name_p = f"{f0} & {f1}"
        name_n = f"{f0} e {f1}"
    else:
        name_p = name_n = f"{f0} et al."
    if kind == "p":
        return f"({name_p}, {year})"
    if kind == "n":
        return f"{name_n} ({year})"
    if kind == "y":
        return str(year)
    raise ValueError(kind)


def join_p(*ref_list: dict[str, Any]) -> str:
    inner = "; ".join(intext(ref, "p")[1:-1] for ref in ref_list)
    return f"({inner})"


def _sorted_apa(refs: list[dict[str, Any]]) -> list[str]:
    located = [r for r in refs if r.get("located")]
    located.sort(key=lambda r: ((r.get("authors") or ["zzz"])[0].lower(), r.get("year") or 0))
    return [r["apa"] for r in located]


def build_manuscript(data: dict[str, Any], refs: list[dict[str, Any]]) -> str:
    meta = data["metadados"]
    estudo = data["estudo"]
    autor = meta["autores"][0]
    titulo = " ".join(meta["titulo_provisorio"].split())
    hoje = date(2026, 12, 1)
    r = _index(refs)
    refs_apa = _sorted_apa(refs)

    resumo = (
        "A triagem de infecções transmissíveis pela transfusão produz três objetos "
        "que o serviço precisa nomear em voz alta: resultado reagente, infecção "
        "confirmada e falso-positivo. Esta revisão narrativa sintetiza 18 estudos "
        "com DOI validado na CrossRef sobre notificação, retorno, encaminhamento, "
        "reentrada e comunicação, sem fundir as taxas de serviços diferentes. O "
        "comparecimento muda com o denominador. Em uma série, 23,3% dos doadores "
        "com triagem reagente responderam à convocação. Em outra, 63,08% dos "
        "repetidamente reagentes vieram ao aconselhamento. Quando o telefone "
        "alcançava a pessoa, 98,2% dos contatados compareceram, e o cadastro "
        "incompleto foi o limite para os demais. Comparecer abre outra perda: "
        "tratamento em seis meses para 26,6% dos que responderam em um serviço, "
        "e terapia antirretroviral para 32,2% dos que vieram ao aconselhamento de "
        "HIV em outro. Aviso de reentrada melhorou a atitude diante da doação e a "
        "nota da comunicação, sem diferença significativa no sofrimento nem na "
        "vontade de doar de novo. Segunda reação falso-positiva foi mais comum na "
        "mesma plataforma e em doadores novos. Em hemocentros brasileiros, 97% dos "
        "doadores com HIV julgaram o aconselhamento importante para procurar "
        "cuidado, e 61% relataram estigma moderado. Os resumos quase não nomeiam "
        "a profissão de quem notifica. O que sustentam é o conteúdo do ato."
    )

    keywords = (
        "notificação de doadores; aconselhamento pós-doação; triagem sorológica; "
        "resultado falso-positivo; infecção transmissível por transfusão; hemoterapia"
    )

    cover = f"""# {titulo}

{autor['nome']}
{autor['afiliacao']}
ORCID: {autor['orcid']}

**Nota do autor**
Correspondência: {autor['nome']}, {autor['email']}.
Financiamento: {meta['financiamento']}
Conflitos de interesse: {meta['conflitos_interesse']}
Ética: {meta['etica']['declaracao']}

---

## Resumo

{resumo}

**Palavras-chave:** {keywords}

---

## Abstract

Infectious disease screening of blood donations yields three results a service must say aloud: a reactive screen, a confirmed infection, and a false-positive result. This narrative review synthesizes 18 CrossRef-validated studies on notification, return, referral, re-entry, and communication, without pooling rates across unlike services. Attendance depends on the denominator. In one series, 23.3% of donors with a reactive screen responded to notification. In another, 63.08% of repeat-reactive donors attended counseling. When the telephone reached the person, 98.2% of those contacted attended, and an incomplete register was the barrier for the rest. Attendance opens a further loss: treatment within six months for 26.6% of responders in one service, and antiretroviral therapy for 32.2% of those who attended HIV counseling in another. Telling donors that re-entry was possible improved attitude toward donation and the rating of communication, with no significant difference in distress or willingness to donate again. A second false-positive reaction was more common on the same testing platform and among new donors. In Brazilian blood centers, 97% of donors with HIV rated counseling important for seeking care, and 61% reported moderate stigma. The abstracts rarely name the profession of the person who notifies. What they support is the content of the act.

**Keywords:** donor notification; postdonation counseling; serological screening; false-positive result; transfusion-transmissible infection; hemotherapy

---
"""

    introducao = f"""## Introdução

Doar sangue inclui, no mesmo encontro, uma conversa de aptidão e uma bateria de testes para infecções transmissíveis pela transfusão. O teste protege quem receberá o componente. O resultado, quando reagente ou falso-positivo, volta para quem doou. {intext(r['charlton'], 'n')} lembram que doadores são população de baixa prevalência: perguntas pré-doação, autoexclusão e reteste de quem já reagiu reduzem a frequência de infecção em relação à população geral, e prevalência baixa reduz o valor preditivo positivo. Reação de triagem, nesse regime, pede teste confirmatório para separar infecção de reação falsa, e a consequência administrativa é inaptidão temporária ou permanente conforme essa separação. Sem a frase que explica a diferença, o doador recebe um rótulo único para três situações.

Antes mesmo do resultado, a triagem depende do que a pessoa declara. {intext(r['wong'], 'n')} aplicaram questionário anônimo a 1.143 doadores de língua chinesa em Hong Kong, ao longo de quatro semanas de 2012, logo depois da doação. Relato de injeção de droga ocorreu em 0,2%, sexo com profissional do sexo em 1,7% e sexo com parceiro com HIV em 0,3%. Ninguém relatou ter recebido pagamento por sexo. Entre homens, 1,5% relataram comportamento sexual com pessoa do mesmo sexo. Não revelar conduta que deveria inaptar associou-se a sexo masculino (razão de chances [RC] 31,1; intervalo de confiança de 95% [IC 95%] 3,7 a 263,6), a múltiplos parceiros sexuais (RC 89,7; IC 95% 28,7 a 279,9) e a inaptidão temporária prévia (RC 11,4; IC 95% 2,5 a 53,3). Se a não conformidade suspeita entrasse na conta, a prevalência de não revelação poderia chegar a 6,5%. Os intervalos são largos. O que o estudo sustenta, ainda assim, é que uma parcela atravessa as perguntas e só depois a sorologia, ou o aconselhamento, encontra o que a pergunta não colheu.

O falso-positivo acrescenta um terceiro caso, distinto do reagente ainda sem confirmação e distinto da infecção. {intext(r['vo'], 'n')} compararam, em doadores da Blood Systems com doações alogênicas entre 1º de janeiro de 2011 e 31 de dezembro de 2012, quem teve falso-positivo para HIV, HTLV, HBV ou HCV com quem teve testes negativos. Raça negra e etnia hispânica associaram-se a falso-positivo de HCV e de HTLV. Sexo masculino e menor escolaridade associaram-se a falso-positivo de HCV. Idade de 25 a 44 anos associou-se a falso-positivo de HTLV. Doadores de primeira vez tiveram mais falso-positivo de HCV e menos de HBV e de HTLV. Não houve associação significativa entre dados demográficos e falso-positivo de HIV. Questionário aplicado a parte dos casos mostrou níveis baixos de condutas de risco. A conclusão dos autores importa para a frase dita ao doador: o perfil demográfico do falso-positivo de HCV e de HTLV coincide com o da infecção verdadeira, a infecção verdadeira é improvável diante do algoritmo e da avaliação de risco, e a associação demográfica parece não aleatória. Demografia, sozinha, não autoriza tranquilizar nem confirmar.

Há ainda o doador que precisa ouvir um risco incerto, sem marcador reagente na própria amostra. Em 2005, o serviço de sangue da Inglaterra avisou por carta 101 doadores de que poderiam estar em risco de variante da doença de Creutzfeldt-Jakob porque um receptor do sangue deles desenvolveu a doença depois {intext(r['reynolds'], 'p')}. O caso entra nesta revisão como limite da comunicação, não como série de sorologia. Mostra que o modo de avisar deixa marca anos depois, tema que os estudos de falso-positivo retomam com outro desfecho.

A literatura de serviço, sobretudo auditorias indianas e uma série mexicana, mede outra coisa: quantos doadores com triagem reagente atendem ao chamado, e quantos seguem até um serviço de referência {join_p(r['chaurasia'], r['kaur'], r['kotwal'], r['bansal'], r['dubey'], r['lopez'])}. Estudos canadenses, neerlandeses e dinamarqueses medem o que ocorre quando o resultado é falso-positivo e a reentrada existe ou deixa de existir {join_p(r['delage'], r['gregoire'], r['beckman'], r['muller'])}. Um inquérito em hemocentros brasileiros mede estigma e o peso atribuído ao aconselhamento depois da notificação de HIV {intext(r['buccheri'], 'p')}. Uma entrevista mexicana descreve o vínculo entre quem notifica e quem é inapto em definitivo {intext(r['serrano'], 'p')}.

A lacuna é a costura. Taxa de resposta, sofrimento, plataforma de reteste e estigma circulam em artigos que quase não se citam entre si, e a categoria profissional de quem conduz a conversa quase não aparece nos resumos. O objetivo é reunir o que as fontes permitem afirmar sobre o ato, e marcar o que seria inferência organizacional se um serviço atribuir esse ato à enfermagem.

**Objetivo.** {estudo['objetivo']}

**Hipóteses de síntese.**
1. {estudo['hipoteses'][0]}
2. {estudo['hipoteses'][1]}
3. {estudo['hipoteses'][2]}

"""

    metodo = f"""## Método

### Delineamento

Trata-se de {estudo['tipo_estudo'].lower()}. O desenho narrativo foi escolhido porque o corpus mistura auditoria de prontuário, caso-controle, coorte de reentrada, entrevista, inquérito e um texto interpretativo sobre valor preditivo. Esses desenhos não compartilham um desfecho único que autorize, neste manuscrito, uma taxa ponderada de resposta nem uma meta-análise.

### Corpus e critérios

{estudo['amostra']} Incluíram-se artigos de periódico cujo DOI a CrossRef localizou e cuja contribuição incidisse sobre notificação de resultado de triagem ou de risco ao doador, retorno ou encaminhamento, reentrada após falso-positivo, leitura de teste em baixa prevalência, ou aconselhamento e estigma depois da notificação. Ficaram de fora trabalhos centrados em reação vasovagal, motivação para o retorno habitual, deficiência de ferro ou inaptidão por hemoglobina, temas de revisões distintas, bem como resumos de congresso, preprints e cartas sem artigo.

A lista de DOIs foi fixada no arquivo de entrada e validada na API CrossRef antes da redação. Não houve busca sistemática em múltiplas bases, registro de protocolo, seleção em duplicata nem ferramenta formal de risco de viés. A ausência desses passos é limite do desenho. O recorte privilegia periódicos de medicina transfusional, duas séries de aconselhamento com desfecho de encaminhamento ou estigma e um núcleo brasileiro de doadores com HIV. Não se buscou representar a rede de hemocentros de um país.

### Instrumentos e procedimentos

Instrumentos: {"; ".join(estudo['instrumentos'])}.
Procedimentos: {estudo['procedimentos']}

A síntese seguiu seis eixos definidos antes da redação: (1) retorno à notificação, com o denominador explícito; (2) encaminhamento, confirmação e tratamento entre quem comparece; (3) falso-positivo, reentrada e segunda reação; (4) sofrimento e qualidade da comunicação; (5) estigma e vínculo entre notificador e doador; (6) o que desse conjunto pode ser dito na conversa de aconselhamento.

### Análises

{estudo['analises']} A comunicação curta de {intext(r['baiao'], 'n')} não teve resumo na Europe PMC nem no registro PubMed consultado. Usa-se a afirmação publicada no título, e nenhuma porcentagem anterior ou posterior ao algoritmo. Onde o resumo descreve associação sem tamanho de amostra, o tamanho permanece ausente.

### Ética

{meta['etica']['declaracao']}

"""

    resultados = f"""## Resultados

### Denominadores do comparecimento

Os seis relatos de retorno medem populações que o nome “doador reagente” esconde. A Tabela 1 fixa, para cada fonte, quem entrou na conta e o que se contou como resposta. Sem essa coluna, 23% e 98% pareceriam contradição.

{intext(r['chaurasia'], 'n')} rastrearam 113.014 doações triadas para HIV, HBV, HCV e sífilis por sorologia e teste de ácido nucleico. Houve 2.838 resultados reagentes de triagem (2,51%): 1,38% HBV, 0,54% HCV, 0,27% HIV e 0,32% sífilis. Esses percentuais são de triagem reagente, não de infecção confirmada. Responderam à notificação 662 doadores (23,3%). A resposta foi maior entre doadores voluntários do que entre doadores de reposição (43,6% e 21,2%). Dos que responderam, 373 (56,3%) compareceram à primeira avaliação na especialidade de referência. Em seis meses, 176 dos 662 (26,6%) haviam recebido tratamento.

{intext(r['kaur'], 'n')} examinaram, de 1º de abril de 2011 a 30 de junho de 2012, 15.844 doadores, dos quais 172 foram reagentes para marcadores de infecção transmissível. Cartas foram enviadas a todos. Sessenta responderam e foram aconselhados. As taxas de aconselhamento informadas por marcador foram 49% para HBsAg, 45,5% para HCV, 50% para HIV e 17% para sífilis. O resumo não define o denominador de cada uma dessas quatro taxas. Elas não são somadas aqui à fração 60 em 172, porque o texto recuperado não mostra que os dois números usem a mesma base. O achado que o resumo sustenta sem essa conta é operacional: em cenário de poucos recursos, com sigilo mantido a cada passo, a maioria dos reagentes não chegou à sala de aconselhamento, e a sífilis teve a menor taxa entre as quatro informadas.

{intext(r['kotwal'], 'n')} contaram, em 2012, 15.322 unidades e 464 doadores sororreagentes: 47 HIV, 284 HBsAg, 49 HCV e 84 VDRL. O contato telefônico alcançou 229 (49,4%). Os outros 235 (50,6%) foram avisados por correio. Dos 229 contatados por telefone, 225 compareceram ao aconselhamento individual (98,2%): 221 no primeiro chamado, três no segundo e um no terceiro. Os quatro que não compareceram eram um caso de HIV e três de HBsAg. Os 235 restantes não responderam a comunicação alguma. O resumo ainda registra que 94,75% dos doadores notificados procuraram um profissional de saúde quando a instrução era clara. “Notificados”, nesse parágrafo, é o termo dos autores. Não se reescreve 94,75% como se fosse 225 dividido por 229, porque o resumo apresenta os dois números em frases distintas.

O padrão reaparece quando o marcador é só HIV. {intext(r['bansal'], 'n')} auditaram dois anos e 60.907 doações, com 124 doadores HIV-reagentes (0,2%). Cento e onze foram informados. Treze ficaram de fora por erro de dados cadastrais. Oitenta e sete (78%) souberam por telefone e 24 (22%) por carta confidencial. Dos 111 informados, 62 (55,8%) vieram ao aconselhamento individual. O denominador do comparecimento, portanto, já exclui quem o cadastro não alcançou.

No México, {intext(r['lopez'], 'n')} analisaram 41.790 doadores. Marcador positivo para uma ou mais infecções triadas ocorreu em 1.585 (3,79%). A notificação de resultado sorológico, no conjunto dos doadores, alcançou 4.163 pessoas (9,96% do total). Entre os positivos, a taxa média de notificação foi 17,48%. O extremo superior foi o anti-HBc (26,63%) e o inferior foi o HBsAg (4,17%). Por telefone, contataram-se 157 doadores positivos, e 91 deles (57%) voltaram ao banco de sangue para receber o resultado. Idade modificou o retorno: doadores de 18 a 24 anos e de 25 a 39 anos tiveram, na formulação dos autores, 4,71 e 1,64 vezes menos chance de voltar do que a taxa de todas as idades. O conselho dado antes da doação, sobre risco e sobre a importância de voltar, não se refletiu nessa taxa, que os autores consideram inferior a relatos internacionais. O dado que a série acrescenta é o cadastro: sem registro que permita achar a pessoa, a sorologia termina no laboratório.

{intext(r['dubey'], 'n')} partiram de outro corte, o doador repetidamente reagente para marcador viral, em cinco anos de registros. De 1.991, responderam ao chamado 1.256 (63,08%). Distância longa e agenda cheia foram os motivos mais citados para não responder. Falta de privacidade e falta de entendimento foram os motivos principais para não ter revelado informação pertinente na doação. O segundo motivo liga esta auditoria ao questionário de {intext(r['wong'], 'n')}: a conversa posterior encontra o que a pergunta anterior não colheu, e a privacidade é parte da causa.

**Tabela 1**

*Comparecimento após notificação, com o denominador que cada resumo declara*

| Fonte | Quem entrou na conta | O que foi contado | Estimativa no resumo |
| --- | --- | --- | --- |
| {intext(r['chaurasia'], 'p')} | 2.838 triagens reagentes em 113.014 doações | Resposta à notificação | 662 (23,3%); voluntários 43,6%, reposição 21,2% |
| {intext(r['kaur'], 'p')} | 172 reagentes em 15.844 doadores | Resposta e aconselhamento | 60 aconselhados; taxas por marcador sem denominador explícito |
| {intext(r['kotwal'], 'p')} | 464 sororreagentes; 229 alcançados por telefone | Comparecimento entre os contatados | 225/229 (98,2%); 235 sem resposta a comunicação alguma |
| {intext(r['bansal'], 'p')} | 124 HIV-reagentes; 111 informados | Comparecimento ao aconselhamento | 62/111 (55,8%); 13 excluídos por cadastro errado |
| {intext(r['lopez'], 'p')} | 1.585 positivos em 41.790 doadores | Notificação de positivos e retorno após telefonema | Taxa média de notificação 17,48%; 91/157 (57%) voltaram |
| {intext(r['dubey'], 'p')} | 1.991 repetidamente reagentes | Resposta ao aconselhamento | 1.256 (63,08%) |

A Tabela 1 é o teste da H1. A amplitude de 17,48% a 98,2% descreve perguntas diferentes. Fundi-las numa “taxa de adesão” apagaria o fato de que o telefone, quando completa a ligação, produz comparecimento alto, e de que o cadastro incompleto produz o resto {join_p(r['kotwal'], r['bansal'], r['lopez'])}.

### Depois que a pessoa entra na sala

Chegar ao aconselhamento não é o último passo que os resumos medem. Em {intext(r['chaurasia'], 'n')}, 56,3% dos que responderam foram à primeira consulta de referência, e 26,6% dos que responderam estavam em tratamento aos seis meses. Em {intext(r['bansal'], 'n')}, 51 dos 62 que compareceram (82,2%) foram a um centro integrado de aconselhamento e testagem depois da conversa, e 20 dos 62 (32,2%) estavam em terapia antirretroviral no seguimento de seis meses. Em {intext(r['dubey'], 'n')}, 634 dos aconselhados (50,48%) de fato visitaram o centro de referência indicado, em seguimento de seis meses após o encaminhamento. Três serviços, três marcadores ou conjuntos de marcadores, três frações. O que se repete é a queda entre a sala do banco de sangue e o serviço que trata.

{intext(r['bansal'], 'n')} concluem que a resposta à notificação e ao tratamento é baixa em países em desenvolvimento e recomendam reforçar a triagem e o aconselhamento pré-doação feitos por pessoa treinada, além de educar o doador sobre infecções transmissíveis para ampliar conhecimento e reduzir ansiedade. A recomendação é dos autores do auditório de HIV. Este manuscrito não a transforma em tamanho de efeito: o resumo não compara um grupo com conselheiro treinado e um grupo sem esse conselheiro.

{intext(r['kaur'], 'n')} descrevem o conteúdo oferecido a quem respondeu: confirmação, avaliação, tratamento precoce e prevenção da transmissão, com tentativa de sigilo em cada etapa. O programa existia porque, no contexto que relatam, a triagem de HIV, HBsAg e HCV era obrigatória antes da transfusão e o doador não era informado do resultado reagente. A iniciativa local de passar a informar é, no artigo, parte do cuidado do doador e questão de saúde pública. O desafio que o título anuncia permanece numérico no resumo: a maior parte não chegou a ouvir esse conteúdo.

### Falso-positivo, plataforma e segunda reação

{intext(r['charlton'], 'n')} organizam a leitura laboratorial que a conversa depois precisa acompanhar. Reação falsa é mais frequente quando a prevalência é baixa, porque o valor preditivo positivo cai. Reação falsamente negativa pode vir de falha de controle de qualidade, de fisiopatologia do doador ou do modo de processar a amostra, inclusive pool. Resultado reagente de triagem pede confirmação. Inaptidão temporária corresponde, no texto, à reação falsa, e inaptidão permanente à triagem confirmada. O artigo é um “como interpreto”, com exemplos de sorologia e de biologia molecular, e traz orientação para validar o ensaio no ambiente local e vigiar taxas de positividade. Não traz, no resumo, uma prevalência de falso-positivo para ser citada como cifra deste corpus.

O caso-controle de {intext(r['vo'], 'n')} mostra por que a frase “deve ser falso, pelo seu perfil” é frágil. As mesmas características que se associam a infecção verdadeira associam-se a falso-positivo de HCV e de HTLV, ao passo que condutas de risco, no questionário dos falso-positivos, foram baixas, e o algoritmo torna a infecção verdadeira improvável. Aconselhar com demografia no lugar da confirmação erra nos dois sentidos.

Quando a reentrada existe, o modo de dizer altera parte da experiência e deixa outra intacta. {intext(r['delage'], 'n')} compararam doadores inaptos em definitivo com doadores elegíveis para reentrada, ambos notificados de falso-positivo, por escalas de cinco pontos. Atitude diante da doação foi mais favorável no grupo com reentrada possível (3,94 ± 0,11 contra 4,21 ± 0,09; p = 0,0276). A qualidade percebida da comunicação também foi maior (2,72 ± 0,12 contra 3,08 ± 0,10; p = 0,0108). Sofrimento psicológico e desejo de doar no futuro não diferiram de modo significativo. O resumo não informa o número de pessoas em cada grupo. O que informa é suficiente para a H2: o aviso de reentrada mexe na predisposição e na nota dada ao recado, e o sofrimento permanece.

O mesmo centro, a partir de 25 de maio de 2010, passou a permitir reentrada após falso-positivo de HIV, HBV, HCV ou sífilis, com inaptidão definitiva se uma segunda reação falso-positiva ocorresse na qualificação ou depois {intext(r['gregoire'], 'p')}. A participação no programa foi de 42,1%. Não se qualificaram para reentrada 25,6%. A falha na qualificação foi de 2,7% em plataforma diferente da que gerou o primeiro resultado e de 42,9% na mesma plataforma (p < 0,0001). Depois da reentrada, inaptidão por segundo falso-positivo aos três anos ocorreu em 8,4% no conjunto, em 1,8% com plataforma diferente e em 21,4% com a mesma plataforma (p < 0,0001). Na mesma plataforma, HIV e HCV produziram mais inaptidão na qualificação do que HBV. Na análise multivariada, plataforma diferente reduziu o risco de segunda inaptidão, e o risco foi maior para HIV, HCV e sífilis do que para HBV, e maior para doadores novos quando o teste usava a mesma plataforma. Reentrada bem-sucedida, na conclusão dos autores, é mais frequente quando o reteste muda de plataforma. {intext(r['delage'], 'n')} e {intext(r['gregoire'], 'n')} descrevem a política de um mesmo serviço canadense em dois desfechos, experiência subjetiva e segunda reação. Contá-los como duas redes de sangue independentes inflaria a evidência.

Na Dinamarca, entre janeiro de 2021 e novembro de 2023, 38.962 doadores realizaram 223.323 doações, com 216 resultados falso-positivos de triagem nos ensaios Abbott Alinity (HBsAg, anticorpo do HCV, anticorpo e antígeno do HIV) e Roche Cobas MPX {intext(r['muller'], 'p')}. Dos doadores com um primeiro falso-positivo que doaram de novo no período, 83, e 56 destes (67,5%) tiveram um segundo. A inaptidão por segundo falso-positivo atingiu 0,2% dos doadores. Doador novo com um primeiro episódio teve risco maior de segundo episódio (razão de chances ajustada 6,06; IC 95% 1,17 a 31,55), ocorrência descrita em 89,5% dos casos nesse grupo. O intervalo é largo: a estimativa pontual não deve ser lida como precisão de seis vezes. A direção que o intervalo ainda sustenta, e que coincide com {intext(r['gregoire'], 'n')} quanto ao doador novo na mesma plataforma, é que o primeiro falso-positivo em quem doa pela primeira vez concentra a recorrência. Os autores levantam a hipótese de que valha inaptar esse grupo já no primeiro episódio, por razões éticas e de custo, e de que fatores independentes do lote expliquem repetição anos depois. A hipótese de inaptar de saída é proposta deles, não política medida por ensaio neste corpus.

**Tabela 2**

*Estimativas de falso-positivo e de reentrada reproduzidas dos resumos*

| Eixo | Estimativa | Fonte |
| --- | --- | --- |
| Atitude (escala de 5 pontos) | 3,94 ± 0,11 sem reentrada; 4,21 ± 0,09 com reentrada possível (p = 0,0276) | {intext(r['delage'], 'p')} |
| Qualidade da comunicação | 2,72 ± 0,12 e 3,08 ± 0,10 (p = 0,0108); sofrimento e desejo de doar sem diferença significativa | {intext(r['delage'], 'p')} |
| Participação na reentrada | 42,1%; falha na qualificação 25,6% | {intext(r['gregoire'], 'p')} |
| Falha na qualificação por plataforma | 2,7% em plataforma diferente; 42,9% na mesma (p < 0,0001) | {intext(r['gregoire'], 'p')} |
| Segunda inaptidão em 3 anos | 8,4% no conjunto; 1,8% e 21,4% conforme a plataforma | {intext(r['gregoire'], 'p')} |
| Segundo falso-positivo entre quem doou de novo | 56/83 (67,5%); 0,2% dos doadores inaptos por segundo episódio | {intext(r['muller'], 'p')} |
| Doador novo, segundo episódio | RC ajustada 6,06 (IC 95% 1,17 a 31,55); 89,5% dos casos | {intext(r['muller'], 'p')} |

### O que a pessoa entende e quanto tempo isso dura

Dez entrevistas em profundidade com doadores de sangue total dos Países Baixos, inaptos por duas reações falso-positivas e avisados por carta entre abril e outubro de 2023, mostraram respostas díspares {intext(r['beckman'], 'p')}. Houve quem se sentisse tranquilo pelos protocolos de segurança. A maioria relatou sofrimento psicológico. Os temas foram reação emocional, meio de contato, comunicação de seguimento, vínculo com o serviço Sanquin e motivação altruísta. Um inquérito a membros da European Blood Alliance, sem número de respondentes no resumo, encontrou práticas variadas de notificação, protocolos de rejeição diversos, poucos estudos de reação do doador e medidas de apoio heterogêneas. Com n = 10 e seleção de quem teve duas reações, o relato descreve a experiência de quem já repetiu o falso-positivo. Não estima a frequência de sofrimento entre todos os inaptos do país.

O acompanhamento inglês de notificação de risco de variante da doença de Creutzfeldt-Jakob separa o conteúdo (risco incerto, sem teste que feche o diagnóstico na época do aviso) do veículo (carta) {intext(r['reynolds'], 'p')}. Dos 101 doadores avisados em 2005, o questionário de 2009 foi respondido por 56 de 90, em geral doadores de repetição, nascidos no Reino Unido, com mais de 45 anos. Quatro anos depois, surpresa persistia em 44%, abalo em 44% e preocupação em 50%, e dez pessoas relatavam sentir-se deprimidas. Trinta por cento não sabiam se tinham ou não a doença. Para avisos futuros, 57% ainda preferiam carta detalhada e 36% preferiam conversa presencial. O achado útil para a sorologia é estreito: incerteza prolongada deixa ansiedade anos depois, e o canal preferido não é o mesmo para todos. Transferir 44% ou 50% para doadores com HIV reagente seria outro estudo.

No México, entrevistas com 13 notificadores e 25 doadores em inaptidão permanente trataram a revelação como um conjunto: resultado sorológico, sentido médico, explicação breve do que a inaptidão significa para doações futuras e plano a seguir {intext(r['serrano'], 'p')}. Os notificadores tendiam a cumprir o protocolo padrão mesmo reconhecendo efeitos psicológicos e sociais de informar uma doença possível e a inaptidão definitiva. Os doadores descreveram afetação psicológica e social variada e valorizaram honestidade, clareza e maior envolvimento de quem notifica. A conclusão dos autores recoloca a função: ainda quando o processo de notificação não equivale a oferecer cuidado médico completo, quem notifica administra o bem-estar do doador, e a notificação permanece ligada à saúde e ao cuidado de cada pessoa. É o único estudo do corpus cujo objeto é explicitamente a relação entre os dois lados da conversa.

### Estigma depois da notificação de HIV no Brasil

{intext(r['buccheri'], 'n')} convidaram pessoas com HIV, entre 2016 e 2017, a voltar ao hemocentro para entrevista assistida por computador, depois de terem participado de um estudo de fatores de risco conduzido de 2007 a 2016. Aceitaram 268 doadores. Quase todos, 262 (97%), classificaram o aconselhamento do hemocentro como muito importante ou importante na decisão de procurar cuidado de saúde. Estigma nulo ou baixo foi relatado por 105 (39%), e estigma moderado por 163 (61%). Orientação heterossexual (RC 2,13; IC 95% 1,08 a 4,22) e comportamento de procura de cuidado (RC 2,46; IC 95% 1,10 a 5,48) aumentaram a chance de relatar estigma moderado. A direção dessa segunda razão de chances importa: quem procurou cuidado, neste corte transversal, teve mais chance de relatar estigma moderado. Isso não mede redução de estigma produzida pelo aconselhamento. Mede coexistência, no mesmo questionário, de procura de cuidado e de percepção de estigma. A frase final dos autores, de que o processo reforça a importância do aconselhamento para o vínculo com o cuidado e para reduzir estigma, é interpretação do artigo. O número que o resumo entrega sem essa interpretação é o de 97% atribuindo importância ao aconselhamento na decisão de procurar cuidado, ao lado de 61% com estigma moderado.

### Algoritmo de sífilis e o que se pode dizer sem o resumo

Dois relatos tratam do algoritmo reverso de sífilis, teste treponêmico na frente e confirmação depois, com consequências diferentes. Em Karnataka, {intext(r['sangthang'], 'n')} triaram 26.329 doadores por ELISA e 388 por imunoensaio de quimioluminescência. Reagiram 134 (0,51%) e 9 (2,3%). O TPHA confirmou 104 e 9, com valor preditivo positivo de 77,61% e 88,9%. A prevalência de sífilis na série histórica citada variou de 0,02% a 0,28%. Os autores registram aumento da prevalência detectada com o algoritmo reverso em relação à estratégia tradicional, e concluem que o descarte de bolsas pode subir um pouco enquanto a segurança do componente aumenta. Valor preditivo de 77,61% significa que uma parcela dos ELISA reagentes não se confirmou. Essa parcela é o grupo que a notificação precisa não tratar como diagnóstico fechado.

{intext(r['baiao'], 'n')} publicaram comunicação curta cujo título afirma que o algoritmo reverso reduziu os resultados falso-positivos a menos da metade em doadores brasileiros. O registro consultado no PubMed e na Europe PMC não trouxe resumo com as proporções anterior e posterior. Nenhuma porcentagem desse antes e depois é reproduzida aqui. O que se retém é a existência de evidência brasileira, em comunicação curta, na direção de menos falso-positivo, direção que não se cola ao aumento de detecção descrito na Índia. Os dois artigos respondem a perguntas vizinhas: um estima valor preditivo e descarte, o outro anuncia redução de falso-positivo sem que o número tenha sido recuperado.

### O que a conversa pode carregar

Nenhum resumo deste corpus informa a fração de notificações feitas por enfermeiras, nem compara roteiro conduzido por enfermagem com roteiro conduzido por outra categoria. {intext(r['serrano'], 'n')} falam em notificador. {intext(r['dubey'], 'n')} recomendam conselheiro treinado. {intext(r['kaur'], 'n')} descrevem sigilo e conteúdo. {intext(r['bansal'], 'n')} recomendam pessoa treinada já na triagem pré-doação. A H3 permanece conceitual: o ato está descrito, a profissão está por atribuir no organograma de cada serviço.

A Figura 1 ordena os passos que os eixos sustentam. Não é protocolo testado. A Tabela 3 separa o que a conversa pode afirmar do que exigiria estudo novo.

**Figura 1**

*Percurso conceitual da notificação de resultado infeccioso. Síntese dos eixos; não é algoritmo validado em ensaio.*

1. Separar, antes da frase ao doador, triagem reagente, infecção confirmada e falso-positivo, porque prevalência baixa reduz o valor preditivo e a confirmação é que decide a inaptidão {join_p(r['charlton'], r['vo'])}.
2. Completar o contato. Cadastro errado e telefone que não completa a ligação são a primeira perda, anterior à recusa {join_p(r['kotwal'], r['bansal'], r['lopez'])}.
3. Dizer o resultado, o sentido médico, o efeito sobre doações futuras e o plano, com sigilo e privacidade, porque a falta de privacidade já aparece como motivo de não revelação {join_p(r['serrano'], r['kaur'], r['dubey'])}.
4. Registrar se a pessoa chegou ao serviço de referência e, quando couber, se iniciou tratamento, porque o comparecimento ao banco de sangue não mede essa etapa {join_p(r['chaurasia'], r['bansal'], r['dubey'])}.
5. Se o resultado for falso-positivo e a reentrada existir, dizê-la, e dizer também que o sofrimento pode permanecer e que retestar na mesma plataforma concentra uma segunda reação {join_p(r['delage'], r['gregoire'], r['muller'], r['beckman'])}.
6. No HIV confirmado, tratar o aconselhamento como parte da decisão de procurar cuidado, sem prometer que a conversa apaga o estigma medido no mesmo questionário {intext(r['buccheri'], 'p')}.

**Tabela 3**

*O que o aconselhamento pode sustentar com este corpus, e o que não pode*

| Conduta na conversa | Apoio no corpus | O que este corpus não autoriza |
| --- | --- | --- |
| Nomear triagem, confirmação e falso-positivo como categorias distintas | Valor preditivo em baixa prevalência e sobreposição demográfica {join_p(r['charlton'], r['vo'])} | Tranquilizar pelo perfil demográfico ou dispensar a confirmação |
| Investir no cadastro e no telefonema antes de concluir que o doador recusou | 98,2% de comparecimento entre contatados; perdas por dado errado {join_p(r['kotwal'], r['bansal'])} | Fixar uma meta única de resposta para qualquer hemocentro |
| Explicar reentrada quando o algoritmo a prevê | Atitude e qualidade da comunicação melhoram; sofrimento não difere {intext(r['delage'], 'p')} | Afirmar que a pessoa deixará de sofrer ou voltará a doar |
| Preferir outra plataforma no reteste de reentrada | Falha de 2,7% contra 42,9% na qualificação {intext(r['gregoire'], 'p')} | Garantir qualificação a quem muda de equipamento |
| Verificar o encaminhamento meses depois | Quedas até tratamento, centro de testagem e centro de referência {join_p(r['chaurasia'], r['bansal'], r['dubey'])} | Contar aconselhamento feito como tratamento iniciado |
| Atribuir o ato a uma categoria profissional | O notificador administra bem-estar e clareza {intext(r['serrano'], 'p')} | Afirmar que ensaios testaram enfermeira contra outro profissional |

"""

    discussao = f"""## Discussão

### Leitura das hipóteses

H1 encontra apoio na coluna de denominadores, não numa média. Resposta de 23,3% entre todas as triagens reagentes {intext(r['chaurasia'], 'p')}, notificação média de 17,48% entre positivos {intext(r['lopez'], 'p')}, resposta de 63,08% entre repetidamente reagentes {intext(r['dubey'], 'p')} e comparecimento de 98,2% entre quem o telefone alcançou {intext(r['kotwal'], 'p')} descrevem cortes diferentes. Erro cadastral retirou 13 de 124 doadores HIV-reagentes antes mesmo do convite {intext(r['bansal'], 'p')}. Distância e agenda explicam não resposta num serviço {intext(r['dubey'], 'p')}. Voluntário e doador de reposição não respondem na mesma proporção {intext(r['chaurasia'], 'p')}. H1 fica assim: a taxa única de adesão mistura falha de contato e decisão da pessoa. Serviço que publica só o percentual de “notificados que não voltaram”, sem dizer quantos telefones existiam, descreve o cadastro com a linguagem da recusa.

H2 também encontra apoio, com a ressalva que {intext(r['delage'], 'n')} já escreveram no resumo. Informar reentrada associa-se a atitude mais favorável e a melhor nota da comunicação, e não se associa a menos sofrimento nem a maior desejo de doar outra vez. {intext(r['beckman'], 'n')}, em dez pessoas com duas reações, encontram maioria em sofrimento e minoria tranquila pelo protocolo de segurança. {intext(r['reynolds'], 'n')}, em outro conteúdo de risco, encontram surpresa, abalo e preocupação quatro anos depois da carta, com 30% ainda sem saber se tinham a doença. A segunda metade da H2 é laboratorial. Plataforma igual concentra a falha de reentrada e a segunda inaptidão {intext(r['gregoire'], 'p')}. Doador novo concentra o segundo falso-positivo, com intervalo de confiança largo {intext(r['muller'], 'p')}. H2 não diz que a reentrada apaga o dano da notícia. Diz que o texto do aviso e o equipamento do reteste são decisões com desfecho medido, e que o sofrimento pede outra resposta além da frase “você pode voltar”.

H3 é conceitual e deve permanecer rotulada assim. O corpus mostra o conteúdo da conversa e a queda entre a conversa e o tratamento {join_p(r['serrano'], r['chaurasia'], r['bansal'], r['dubey'])}. Mostra também que privacidade e entendimento faltaram na revelação de risco antes da doação {join_p(r['dubey'], r['wong'])}. Não mostra um ensaio em que a enfermeira seja o fator sob teste. Atribuir o roteiro da Figura 1 à enfermagem é inferência de organização do trabalho, válida onde essa categoria já conduz a entrevista do doador, e inválida como resultado empírico deste manuscrito. {intext(r['serrano'], 'n')} oferecem a formulação mais próxima de um papel: quem notifica administra bem-estar, ainda quando não oferece o cuidado médico inteiro.

### Interpretação

Três distinções evitam leitura frouxa. A primeira é entre descarte da bolsa e destino de quem doou. A triagem existe para o receptor. A notificação existe porque o mesmo resultado incide sobre uma pessoa que veio voluntariamente e que pode transmitir fora da transfusão, ou que pode estar inapta sem estar infectada {join_p(r['chaurasia'], r['charlton'])}. Tratar a notificação como papelada posterior ao descarte inverte a ordem que as auditorias medem: sem contato, não há encaminhamento.

A segunda é entre reagente e infectado. Os 2,51% de {intext(r['chaurasia'], 'n')} são triagem reagente. Os 0,2% de {intext(r['bansal'], 'n')} são doadores HIV-reagentes, dos quais uma fração dos que compareceram estava em terapia meses depois. Os 268 de {intext(r['buccheri'], 'n')} são pessoas com HIV que voltaram para uma entrevista. Valor preditivo de 77,61% no ELISA treponêmico deixa uma minoria não confirmada pelo TPHA {intext(r['sangthang'], 'p')}. A frase única “você tem a infecção” cobre mal esses três conjuntos. A frase que o corpus sustenta nomeia o estágio do teste.

A terceira é entre serviços que compartilham regulamento e serviços que replicam um achado. As auditorias indianas ocorrem sob um plano nacional de segurança do sangue que tornou a notificação parte do cuidado do doador {join_p(r['kaur'], r['dubey'], r['bansal'])}. Isso as torna comparáveis no problema e as impede de serem cinco medidas da mesma taxa. O par canadense é um serviço em dois artigos {join_p(r['delage'], r['gregoire'])}. A Dinamarca é outro país e outro par de plataformas {intext(r['muller'], 'p')}. O Brasil entra com estigma após HIV e com uma comunicação curta de sífilis, não com uma auditoria nacional de retorno {join_p(r['buccheri'], r['baiao'])}.

### Implicações para a prática

Com o corpus em mãos, um serviço de hemoterapia pode examinar, sem copiar a meta de um hospital indiano nem o algoritmo de reentrada canadense: (a) se o cadastro permite achar o doador, dado que o telefone completo muda o comparecimento de ordem de grandeza {join_p(r['kotwal'], r['lopez'], r['bansal'])}; (b) se a frase distingue triagem, confirmação e falso-positivo {join_p(r['charlton'], r['vo'], r['sangthang'])}; (c) se, havendo reentrada, ela é dita, e se o reteste pode ocorrer em outra plataforma {join_p(r['delage'], r['gregoire'])}; (d) se há encaminhamento com verificação meses depois, porque tratamento e terapia antirretroviral são frações menores que o comparecimento à sala {join_p(r['chaurasia'], r['bansal'], r['dubey'])}; (e) se a privacidade da sala permite a revelação que a triagem pré-doação não obteve {join_p(r['dubey'], r['wong'], r['kaur'])}; (f) se, no HIV, o aconselhamento é reconhecido pela própria pessoa como parte da decisão de procurar cuidado, sem promessa de estigma zero {intext(r['buccheri'], 'p')}; (g) se quem conduz a conversa, qualquer que seja o cargo, tem o roteiro e o tempo que {intext(r['serrano'], 'n')} descrevem como honestidade, clareza e envolvimento.

Nada disso fixa o texto legal de um país que não foi lido artigo por artigo nesta revisão, nem a dose de apoio psicológico, nem a plataforma obrigatória de um hemocentro brasileiro. O que se transfere é a lógica: denominador explícito, confirmação antes do rótulo, reentrada dita quando existe, encaminhamento conferido, sofrimento não dado como resolvido pela boa notícia laboratorial.

Onde a entrevista do doador é trabalho de enfermagem, esse conjunto é conteúdo de protocolo de enfermagem por atribuição de tarefa. A evidência que falta, e que um ensaio teria de produzir, é se o profissional de enfermagem, com esse roteiro, altera retorno, entendimento ou vínculo com o cuidado em relação a outro arranjo. Até lá, omitir a frase que separa reagente de confirmado deixa o doador com o rótulo que o valor preditivo, em população de baixa prevalência, justamente desfaz {intext(r['charlton'], 'p')}.

### Limitações

A revisão é narrativa. Não houve estratégia de busca com fluxo de seleção, leitura independente, avaliação formal de risco de viés nem meta-análise. Nenhuma taxa foi ponderada pelo tamanho do serviço. Vários resumos não trazem tamanho de amostra de subgrupos: os grupos de {intext(r['delage'], 'n')} e o número de serviços da European Blood Alliance em {intext(r['beckman'], 'n')} permanecem ausentes de propósito. A comunicação de {intext(r['baiao'], 'n')} entrou só pelo título. Estimativas com intervalo muito largo, como a razão de chances ajustada de 6,06, foram mantidas com o intervalo, não arredondadas para um slogan {intext(r['muller'], 'p')}. As razões de chances de não revelação em Hong Kong também são largas {intext(r['wong'], 'p')}.

O corpus começa numa lista fechada de DOIs e pode omitir auditorias relevantes, em especial literatura de enfermagem sem DOI na CrossRef ou publicada em periódico que a busca bibliográfica dirigida não trouxe para esta lista. Os estudos de retorno concentram-se em hospitais da Índia e em um banco de sangue mexicano. Os de reentrada concentram-se no Canadá, com um complemento dinamarquês e entrevistas neerlandesas. Generalizar percentuais para a rede brasileira de hemoterapia não decorre desses desenhos. O inquérito brasileiro mede estigma e importância atribuída ao aconselhamento em pessoas com HIV que aceitaram voltar ao hemocentro, não a taxa de notificação de todos os reagentes do país {intext(r['buccheri'], 'p')}.

Dois pares não são replicações independentes. Delage e colaboradores e Grégoire e colaboradores relatam o mesmo centro canadense. As auditorias indianas compartilham um marco de política de sangue e diferem de hospital, de marcador e de denominador. A checagem de originalidade deste pacote é heurística e não substitui verificação comercial de similaridade. Não houve dados primários de doadores.

### Objeções e respostas

Objeção 1: se poucos voltam, o doador não quer saber o resultado. Resposta: quando o telefone alcança a pessoa, o comparecimento no relato de 2012 foi de 98,2% entre os contatados, e a perda maior foi de quem não foi encontrado {intext(r['kotwal'], 'p')}. Treze HIV-reagentes nem foram informados por erro de cadastro {intext(r['bansal'], 'p')}. A objeção descreve parte dos motivos (distância, agenda) e apaga a parte que é falha do serviço {intext(r['dubey'], 'p')}.

Objeção 2: falso-positivo seria um inconveniente laboratorial raro, sem peso clínico. Resposta: o sofrimento não diferiu entre quem soube da reentrada e quem foi inapto em definitivo {intext(r['delage'], 'p')}. A maioria de dez entrevistados com duas reações descreveu sofrimento {intext(r['beckman'], 'p')}. Entre quem doou de novo depois de um primeiro falso-positivo, 67,5% tiveram um segundo {intext(r['muller'], 'p')}. Raro no denominador de todos os doadores (0,2% inaptos por segundo episódio) e pesado no denominador de quem já reagiu uma vez são frases compatíveis. A objeção usa só o primeiro denominador.

Objeção 3: o aconselhamento reduziria o estigma, logo a conversa bastaria. Resposta: 97% atribuíram importância ao aconselhamento na decisão de procurar cuidado, e 61% relataram estigma moderado no mesmo estudo {intext(r['buccheri'], 'p')}. A razão de chances de 2,46 liga procura de cuidado a estigma moderado num corte transversal. Não é o efeito de um aconselhamento que tenha sido comparado com a ausência dele.

Objeção 4: notificação de sorologia e enfermagem seriam assuntos de profissões diferentes. Resposta: os resumos quase não nomeiam profissão, e {intext(r['serrano'], 'n')} definem o notificador pela função de dizer o resultado com clareza e de responder pelo bem-estar de quem ouve. Onde a enfermagem já ocupa essa função na entrevista do doador, o conteúdo da Figura 1 é tarefa dela por organização do serviço. Onde não ocupa, o corpus não serve para criá-la por citação. A objeção acerta ao recusar um ensaio inexistente. Erra se concluir que o conteúdo da conversa pode ficar sem responsável.

"""

    conclusao = f"""## Conclusão

Notificar um resultado de triagem é um cuidado com denominador, com categoria diagnóstica e com desfecho ulterior. H1 recebe apoio das auditorias: a proporção que comparece depende de quem entrou na conta e de o cadastro ter permitido o contato. H2 recebe apoio do ensaio natural de política de reentrada e dos estudos de plataforma: dizer que a reentrada existe melhora atitude e a nota da comunicação, o sofrimento permanece, e a segunda reação falso-positiva concentra-se na mesma plataforma e no doador novo, com incerteza larga na estimativa dinamarquesa. H3 organiza a consequência prática sem fingir um experimento de enfermagem: nomear o estágio do teste, completar o contato, explicar reentrada quando houver, verificar o encaminhamento e sustentar a conversa com sigilo são atos descritos. A profissão de quem os executa é decisão do serviço.

As contribuições deste texto são três. Primeira, recusar uma taxa única de adesão à notificação, porque os denominadores do corpus não coincidem. Segunda, manter no mesmo argumento o falso-positivo e o reagente que segue para tratamento, em vez de arquivar o primeiro como erro de laboratório sem pessoa. Terceira, devolver a conversa a quem notifica, com o limite explícito de que a enfermagem entra como atribuição de tarefa onde já conduz a entrevista, e entra como lacuna de pesquisa onde o cargo não foi medido.

Pesquisa seguinte, com ética própria, pode testar em hemocentro um roteiro breve de notificação, com desfechos de contato efetivo, entendimento da diferença entre triagem e confirmação, comparecimento ao serviço de referência e sofrimento, e com registro da categoria de quem conduz a conversa. Até lá, o mínimo defensável é não chamar de recusa o telefone que não existia, e não chamar de diagnóstico a reação que a confirmação ainda não fechou.

## Agradecimentos

O autor agradece às bases CrossRef, DOI.org, Europe PMC e PubMed pelos metadados e resumos usados na validação das referências. Nenhuma dessas bases revisou o manuscrito.

## Financiamento

{meta['financiamento']}

## Conflitos de interesse

{meta['conflitos_interesse']}

## Referências

"""

    refs_block = "\n\n".join(refs_apa) + "\n"

    apendice = f"""
---

## Apêndice A
### Declarações para submissão

- **Originalidade:** O manuscrito é original, não foi publicado e não está sob avaliação simultânea em outro periódico. Não reproduz o manuscrito de agosto de 2026 sobre reações adversas na doação, o de setembro de 2026 sobre motivação e retenção de doadores, o de outubro de 2026 sobre deficiência de ferro e inaptidão por hemoglobina, nem manuscritos anteriores do autor sobre outros temas.
- **Ética:** {meta['etica']['declaracao']}
- **Disponibilidade de dados:** Não se aplica (revisão narrativa sem dados primários). Estimativas numéricas foram reproduzidas dos resumos citados. A comunicação de Baião e colaboradores entrou apenas pela afirmação do título, porque o resumo não foi recuperado nas bases consultadas.
- **Contribuições CRediT:** Conceitualização, metodologia, investigação, redação (rascunho original e revisão): {autor['nome']}.
- **ORCID:** {autor['orcid']}
- **Revista-alvo sugerida:** {meta.get('revista_alvo', 'a definir')}.
- **Data de geração do pacote:** {hoje.isoformat()}.

## Apêndice B
### Materiais suplementares do pipeline

Arquivos auxiliares gerados nesta execução: `references.bib`, `references.ris`, `verification_report.json`, `revision_log.json`, `cover_letter.md` e `export_checklist.json`.

### Nota de curadoria

A lista de DOIs foi fechada antes da redação. Não se ponderaram taxas de resposta entre serviços. Não se completaram números ausentes nos resumos. Dois artigos canadenses descrevem o mesmo centro (experiência subjetiva da reentrada e segunda reação falso-positiva) e não contam como redes independentes. A comunicação curta sobre algoritmo reverso de sífilis em doadores brasileiros não teve resumo recuperado. A checagem de similaridade é heurística local e não substitui Turnitin ou iThenticate.
"""

    return cover + introducao + metodo + resultados + discussao + conclusao + refs_block + apendice


def build_cover_letter(data: dict[str, Any]) -> str:
    meta = data["metadados"]
    estudo = data["estudo"]
    autor = meta["autores"][0]
    revista = meta.get("revista_alvo", "[revista]")
    titulo = " ".join(meta["titulo_provisorio"].split())
    return f"""# Carta de apresentação / Cover letter

{autor['nome']}
ORCID: {autor['orcid']}
E-mail: {autor['email']}

Prezada Editora / Prezado Editor de *{revista}*,

Encaminho para apreciação o manuscrito intitulado:

**{titulo}**

Trata-se de {estudo['tipo_estudo'].lower()} sobre notificação de resultados de triagem para infecções transmissíveis pela transfusão, retorno e encaminhamento do doador, reentrada após resultado falso-positivo e consequências para a conversa de aconselhamento. O trabalho dialoga com o escopo da revista ao tratar cuidado do doador, falso-positivo de triagem e organização da notificação.

Principais contribuições:
1. Separação explícita dos denominadores de comparecimento (todos os reagentes, os contatados, os repetidamente reagentes), sem fundi-los numa taxa única de adesão.
2. Leitura conjunta do falso-positivo e do resultado que segue para tratamento, com o que a reentrada altera (atitude, nota da comunicação, segunda reação) e o que não altera (sofrimento).
3. Tradução para o ato de aconselhamento do que o corpus autoriza e do que não autoriza, inclusive o limite de que a profissão de quem notifica quase não é medida.

Declaro que o manuscrito é original, não foi publicado e não se encontra sob avaliação em outro periódico. Não há conflitos de interesse. Não houve financiamento externo específico. Por se tratar de revisão de literatura publicada, não se aplica aprovação por comitê de ética em pesquisa.

Atenciosamente,
{autor['nome']}
{autor['email']}
"""
