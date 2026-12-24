# Vídeos automáticos com IA

Skill para o Claude que cria, confere e agenda no TikTok vídeos verticais de cerca de 8 segundos com um personagem fictício feito com IA.

## O que ela faz

Na primeira vez, o Claude pergunta:

1. Como você quer ser chamado.
2. Qual IA de vídeo vai usar: Google Flow, Muse ou Grok. Depois ensina a vincular pelo Chrome.
3. Que personagem você quer: policial, enfermeira, bombeira, brigadista, fazendeira ou outro.
4. O @ do TikTok, os horários e se quer ver cada vídeo antes de agendar.

Depois faz um vídeo de teste. Com o teste aprovado, é só pedir "faz os vídeos de hoje".

## Como instalar

Baixe este repositório (**Code > Download ZIP**), extraia e coloque a pasta com o nome `videos-ia-automaticos` em:

- **Windows:** `C:\Users\SEU_USUARIO\.claude\skills\`
- **Mac:** `~/.claude/skills/`

O arquivo `SKILL.md` precisa ficar direto dentro de `videos-ia-automaticos`. Abra uma conversa nova no Claude Code e diga: **"configurar a automação de vídeo"**.

## O que precisa ter

- Claude Code e a extensão Claude in Chrome
- Conta no TikTok e na IA de vídeo escolhida
- Python, ffmpeg e faster-whisper (se faltar, a skill avisa e pede permissão para instalar)

## Situação dos testes

- **Muse e TikTok:** testados em dezembro de 2026.
- **Google Flow:** testado só para animar uma imagem pronta.
- **Grok:** ainda não testado.

## Regras

Só personagens fictícios e adultos, com farda inventada e o aviso de conteúdo feito com IA ligado.
