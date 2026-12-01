# MemCleaner

Aplicativo desktop para Windows que acompanha o uso de memória física e mostra os processos que mais utilizam memória de trabalho.

## Executar

Baixe ou copie `dist\MemCleaner.exe` para uma pasta no Windows e abra com duplo clique. O aplicativo compilado inclui o necessário para executar e não exige instalar Python nem usar comandos.

Na aba **Visão geral**, escolha o modo manual ou automático e use a caixa para ocultar processos do Windows. O modo automático consulta a lista atual e solicita a redução da memória de até cinco processos não-Windows de maior uso, sem exigir seleção manual. Faz uma passada ao ser ativado e, depois, age acima do limite de alerta, aguardando pelo menos um minuto entre as tentativas. **Otimizar agora** solicita uma passada imediata. No modo manual, selecione processos e use **Reduzir memória selecionada**.

Processos do sistema são protegidos mesmo quando a opção de ocultá-los está desativada. O aplicativo não encerra processos nem altera configurações do sistema. Reduzir o conjunto de trabalho pode fazer um aplicativo selecionado recarregar dados e ficar temporariamente mais lento; o Windows já gerencia a memória automaticamente, e a operação não garante aumento de memória disponível.

O logo fornecido aparece no cabeçalho, na barra de título e como ícone do executável.

Nas **Configurações**, selecione tema claro, escuro ou **padrão do sistema**, além do idioma inglês ou português (padrões: sistema e inglês). A aparência e o idioma têm prévia imediata; use **Salvar configurações** para persistir as alterações. As preferências ficam em `%APPDATA%\MemCleaner\settings.json`.

## Recompilar

Para recriar o executável a partir do código-fonte, instale Python 3 e PyInstaller e execute `build.bat`. O arquivo será gerado em `dist\MemCleaner.exe`. `start.bat` abre esse executável.

## Testes

Execute `python -m unittest` neste diretório (requer Python 3).
