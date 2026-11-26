import ollama

def singleShotChat():
    model = "gemma3:1b"
    response = ollama.chat(
        model=model,
        messages=[{
            'role': 'user',
            'content': 'Why is the sky blue? Explain it as a mathematican!',
        }],
    )
    print(response['message']['content'])


def streamChat(prompt):
    model = "gemma3:4b"
    stream = ollama.chat(
        model=model,
        messages=[{
            'role': 'user',
            'content': prompt,
        }],
        stream=True
    )
    for chunk in stream:
        print(chunk['message']['content'], end='', flush=True)


#singleShotChat()
streamChat("What do you know about AIT Budapest? Aquincum Institute of Technology, founded by Gabor Bojár and focuses on study abroad.")
