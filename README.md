# MemCleaner

## Português

O MemCleaner é um aplicativo leve para Windows que acompanha o uso da memória RAM e ajuda a solicitar a liberação de memória de processos sem encerrá-los.

### Downloads

Na seção **Releases**, baixe **MemCleaner.exe** para executar o aplicativo sem instalar Python ou usar comandos. A seção também inclui os arquivos-fonte nos formatos ZIP e TAR.GZ.

### Funcionamento

- Mostra o uso total e disponível de RAM e lista processos pelo conjunto de trabalho (*working set*).
- No modo manual, permite escolher processos e solicitar ao Windows a redução do conjunto de trabalho.
- No modo automático, seleciona até cinco processos não pertencentes ao Windows, com uso de pelo menos 64 MB; executa uma passada ao ativar e, depois, age quando o uso de memória atinge o limite configurado, respeitando o intervalo de segurança.
- Exibe o progresso gradualmente para manter a interface responsiva.
- Protege processos do Windows e nunca encerra aplicativos.
- Oferece temas claro, escuro e padrão do sistema, além de idiomas inglês e português.

A redução do conjunto de trabalho não garante que a memória disponível aumente. O Windows já gerencia a memória automaticamente; um aplicativo otimizado pode ficar temporariamente mais lento ao acessar dados novamente.

### Desenvolvimento

Para compilar no Windows, instale Python 3 e PyInstaller e execute `build.bat`. O arquivo será criado em `dist\MemCleaner.exe`. `start.bat` inicia esse executável.

Execute os testes com `python -m unittest`.

## English

MemCleaner is a lightweight Windows app that monitors RAM usage and requests memory reduction for processes without terminating them.

### Downloads

From **Releases**, download **MemCleaner.exe** to run the app without installing Python or using command-line steps. The release page also provides the source code as ZIP and TAR.GZ archives.

### How it works

- Shows total and available RAM and lists processes by working set.
- Manual mode lets you choose processes and ask Windows to reduce their working sets.
- Automatic mode selects up to five non-Windows processes using at least 64 MB; it runs once when enabled, then acts when memory usage reaches the configured threshold, respecting a safety cooldown.
- Shows gradual progress to keep the interface responsive.
- Protects Windows processes and never terminates applications.
- Provides light, dark, and system themes, plus English and Portuguese languages.

Reducing a process working set does not guarantee that available memory will increase. Windows already manages memory automatically, and an optimized app may temporarily slow down when it needs to access data again.

### Development

To build on Windows, install Python 3 and PyInstaller, then run `build.bat`. The executable is created at `dist\MemCleaner.exe`. `start.bat` launches it.

Run the tests with `python -m unittest`.
