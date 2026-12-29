STUDYAPP PARA WINDOWS

1. Extraia todo o arquivo ZIP para uma pasta.
2. Feche outras instancias do StudyApp.
3. Execute Install.cmd para instalar no seu usuario e criar atalhos.

Para usar sem instalar, abra StudyApp\StudyApp.exe.
Mantenha a pasta _internal junto do executavel.

Os registros de estudo e a checklist continuam nas configuracoes do seu
usuario Windows, fora da pasta de instalacao.

Para atualizar, feche o app e execute Install.cmd do novo pacote.
Para remover, apague os atalhos StudyApp e a pasta
%LOCALAPPDATA%\Programs\StudyApp. Isso preserva seus registros.

Para gerar outra versao a partir do projeto:
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm StudyApp.spec
