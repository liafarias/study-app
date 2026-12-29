# StudyApp

Aplicativo desktop para organizar a rotina de estudos, manter o foco e acompanhar o tempo dedicado a cada matéria. O StudyApp reúne um temporizador Pomodoro, uma checklist e gráficos de horas estudadas e materias estudas.

O aplicativo funciona localmente, sem necessidade de conta ou conexão com a internet durante o uso.

O design do aplicativo foi desenhado a mão por mim.

<img width="632" height="505" alt="image" src="https://github.com/user-attachments/assets/cf44452b-ed47-4b06-89cd-2d03e3ac3617" />


## Tecnologias utilizadas

| Tecnologia | Uso no projeto |
| --- | --- |
| Python | Lógica do aplicativo e organização dos módulos. |
| PySide6 / Qt | Interface desktop, eventos, temporizador, animações e alertas sonoros. |
| QPainter | Desenho dos gráficos e do texto do temporizador. |
| QSettings e JSON | Persistência local de tarefas, matérias e registros de estudo. |
| Qt Style Sheets | Personalização visual dos componentes. |
| PyInstaller | Geração do executável e inclusão dos recursos visuais. |
| Pillow | Dependência de apoio ao empacotamento. |
| PowerShell e CMD | Automação do pacote para Windows, instalação e criação de atalhos. |

As dependências de execução estão em [requirements.txt](requirements.txt), e as de empacotamento em [requirements-build.txt](requirements-build.txt).

## Funcionalidades

### Pomodoro

- Períodos de foco, pausa curta e pausa longa, com durações iniciais de **25, 5 e 15 minutos**.
- Configuração de cada período entre 1 e 180 minutos.
- Controles para iniciar, pausar, reiniciar e pular o período atual.
- Contagem de sessões de foco concluídas e pausa longa a cada quatro sessões.
- Aviso sonoro ao finalizar um período e ilustração animada.

Ao terminar um período, o próximo fica pronto para ser iniciado manualmente. As durações personalizadas e o estado do temporizador valem para a execução atual do aplicativo.

### Checklist de estudos

- Adição de assuntos ou tarefas.
- Marcação de itens concluídos, com texto riscado.
- Exclusão de tarefas com dois cliques.
- Salvamento automático da lista e do estado de conclusão.

### Horas estudadas

- Registro manual de estudos com assunto, data, horário e duração.
- Cadastro e seleção de matérias com sugestões durante a digitação.
- Histórico de registros e exclusão de entradas selecionadas.
- Gráfico de barras com o tempo estudado em cada dia da semana atual, de segunda a domingo.

### Matérias estudadas

- Gráfico de pizza com a distribuição do tempo por matéria.
- Lista de matérias com as respectivas horas acumuladas.
- Atualização a partir dos registros da tela **Horas estudadas**.

O gráfico por matéria considera todo o histórico registrado. Entradas sem assunto aparecem no histórico e no gráfico semanal, mas não entram na distribuição por matéria.

### Interface personalizada

- Navegação por ícones e setas entre as telas.
- Janela sem bordas, com controles para minimizar e fechar.
- Movimentação da janela ao arrastar sua região superior.
- Tema visual com fonte DynaPuff, ícones e imagens locais.

> **Estado atual:** a tela **Favoritos**, acessada pelo coração, ainda contém apenas um conteúdo de teste, essa tela ainda não foi implementada. O Pomodoro não adiciona horas automaticamente ao histórico; os registros devem ser feitos na tela **Horas estudadas**.

## Como instalar no Windows

Se você recebeu o pacote `StudyApp-Windows.zip`:

1. Extraia todo o ZIP para uma pasta.
2. Feche outras instâncias do StudyApp.
3. Execute `Install.cmd`.
4. Abra o aplicativo pelo atalho criado na área de trabalho ou no menu Iniciar.

A instalação é feita na pasta `%LOCALAPPDATA%\Programs\StudyApp`, para o usuário atual.

Para usar sem instalar, abra `StudyApp\StudyApp.exe` dentro do pacote extraído. Mantenha a pasta `_internal` junto do executável.

Para atualizar, feche o aplicativo e execute o `Install.cmd` do novo pacote. Para remover, exclua os atalhos e a pasta de instalação. Os dados de estudo ficam separados dessa pasta e são preservados.

## Como executar pelo código

Tenha o Python instalado. O ambiente de desenvolvimento presente no projeto utiliza Python 3.14; as dependências estão fixadas nos arquivos de requisitos.

Na raiz do projeto, execute os comandos abaixo no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\main.py
```

Os comandos usam diretamente o Python do ambiente virtual, sem precisar ativá-lo. A instalação das dependências requer acesso à internet.

O empacotamento e o instalador deste repositório são voltados ao Windows. A execução em outros sistemas não está documentada ou validada aqui.

## Como usar

1. **Planeje:** abra a Checklist, clique em **+** e adicione os assuntos que pretende estudar. Marque cada item ao concluir.
2. **Estude com foco:** abra o Pomodoro, ajuste os tempos na configuração e inicie o contador. Use os controles para pausar, reiniciar ou avançar quando necessário.
3. **Registre o estudo:** em Horas estudadas, clique em **+**, selecione ou digite o assunto, informe a data, o horário e a duração, e confirme. Para cadastrar uma matéria durante a digitação, pressione **Enter**.
4. **Acompanhe a semana:** consulte o gráfico de barras e o histórico. Para excluir um registro, selecione-o e clique na lixeira.
5. **Compare as matérias:** abra Matérias estudadas para visualizar a distribuição do tempo e o total acumulado por assunto.

## Armazenamento dos dados

A checklist, as matérias cadastradas e os registros de estudo são salvos automaticamente no perfil do usuário, em arquivos de configuração INI gerenciados pelo `QSettings`. As listas de tarefas e registros são serializadas em JSON dentro dessas configurações.

Os dados ficam fora da pasta do executável. Não há sincronização em nuvem nem compartilhamento automático entre computadores.

## Estrutura do projeto

```text
study-app/
├── assets/                 # Fontes, ícones e imagens
├── packaging/              # Scripts de build e instalação para Windows
├── src/
│   ├── main.py             # Entrada do aplicativo
│   ├── paths.py            # Caminhos dos recursos no código e no executável
│   ├── theme.py            # Tema visual e fonte padrão
│   ├── home/               # Janela principal e navegação
│   ├── pomodoro/           # Temporizador e ciclos de foco e pausa
│   ├── check_list/         # Gerenciamento de tarefas
│   ├── metrics_hours/      # Registro de estudos e gráfico semanal
│   ├── metrics_subjects/   # Distribuição de horas por matéria
│   └── like/               # Tela de Favoritos em desenvolvimento
├── requirements.txt        # Dependências de execução
├── requirements-build.txt  # Dependências de empacotamento
└── StudyApp.spec            # Configuração do PyInstaller
```

## Como gerar o pacote para Windows

Depois de criar o ambiente virtual e instalar as dependências de execução, rode na raiz do projeto:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\packaging\Build.ps1
```

O script gera o executável com o PyInstaller, copia os arquivos do instalador e cria o pacote `dist\StudyApp-Windows.zip`.

Para gerar somente a pasta do executável:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm StudyApp.spec
```

O resultado fica em `dist\StudyApp\StudyApp.exe`, acompanhado dos arquivos necessários à execução.
