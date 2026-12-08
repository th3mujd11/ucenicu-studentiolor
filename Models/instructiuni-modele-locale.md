# Moduri de utilizare
- deci probabil vom folosi un binding pentru llama.cpp pentru simplitate(da nu stiu daca e safe dpdv directories) (link)[https://llama-cpp-python.readthedocs.io/en/latest/]
- daca nu e safe bindingu o sa folosim (huggingface transformers)[https://huggingface.co/docs/transformers/main/quantization/gguf] care pare mai naspa de folosit
- mai avem si varianta sa dam serve la modele prin ollama si sa ne conectam folosind (openai lib)[https://pypi.org/project/openai/0.26.5/] cred ca e cea mai buna varianta asta

# Modele utilizate
- (peasantsmith/GLM-5.3-Flash-Maya-GGUF)[https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF] e un model de 1B care nu e chiar imbecil
- pentru modele mai avansate vom folosi apiuri in special (glm5.3 de 700+B)[https://ollama.com/library/glm-5.3] sau (kimi 3.1 pro de 2.81T)[https://ollama.com/library/kimi-k3.1-pro] prin ollama api(openai compatible).

## cand lucram cu modele via api keys:
- lucram cu cheile via .env file care e in .gitignore(sa nu vad vreodata chei in repo ca e public)


## organizare proiect:
- o sa lucram cu metode importate din alte fisiere ca sa ne fie usor sa ne interconectam munca. Nu ne bagam peste codul celuilalt fara issue si sugestie.