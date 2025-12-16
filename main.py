# ============================================================================
# BIBLIOTECAS NECESSÁRIAS
# ============================================================================
# cv2 (OpenCV): Biblioteca para processamento de imagens e vídeo
# mediapipe: Biblioteca do Google para detecção de poses, mãos, rosto, etc.
import cv2 
import mediapipe as mp 

# ============================================================================
# CONFIGURAÇÃO DO MEDIAPIPE HANDS
# ============================================================================
# Criando referências para os módulos do MediaPipe que vamos usar
mp_hands = mp.solutions.hands  # Módulo de detecção de mãos
mp_drawing = mp.solutions.drawing_utils  # Módulo para desenhar os landmarks na tela

# Inicializando o detector de mãos com os seguintes parâmetros:
hands = mp_hands.Hands(
    static_image_mode=False,  # False = modo vídeo (mais rápido), True = modo imagem estática
    max_num_hands=2,  # Número máximo de mãos a detectar simultaneamente
    min_detection_confidence=0.7,  # Confiança mínima para detectar uma mão (0.0 a 1.0)
    min_tracking_confidence=0.5  # Confiança mínima para rastrear uma mão já detectada
)

# ============================================================================
# CONFIGURAÇÃO DA CÂMERA
# ============================================================================
# Inicializando a captura de vídeo da webcam
# 0 = primeira câmera, 1 = segunda câmera, etc.
# IMPORTANTE: Se você tiver apenas uma câmera, use 0 ao invés de 1
cap = cv2.VideoCapture(1)  # Altere para 0 se tiver apenas uma câmera

# ============================================================================
# ÍNDICES DOS LANDMARKS (PONTOS DE REFERÊNCIA) DA MÃO
# ============================================================================
# O MediaPipe identifica 21 pontos (landmarks) em cada mão
# Cada dedo tem 4 pontos: base, articulação média, articulação superior e ponta
# 
# Pontas dos dedos (os pontos mais distais de cada dedo):
# 4 = polegar, 8 = indicador, 12 = médio, 16 = anelar, 20 = mindinho
pontas_dedos = [4, 8, 12, 16, 20]

# Bases dos dedos (pontos onde os dedos se conectam à palma):
# 3 = base do polegar, 6 = base do indicador, 10 = base do médio,
# 14 = base do anelar, 18 = base do mindinho
bases_dedos = [3, 6, 10, 14, 18]

# ============================================================================
# VERIFICAÇÃO SE A CÂMERA FOI ABERTA COM SUCESSO
# ============================================================================
if not cap.isOpened():
    print("Não detectei cameras")
    exit()

# ============================================================================
# LOOP PRINCIPAL - PROCESSAMENTO DE CADA FRAME DO VÍDEO
# ============================================================================
msg = ""  # Variável para armazenar a mensagem a ser exibida na tela

while True: 
    # Lendo um frame (imagem) da câmera
    # ret = True se conseguiu ler o frame, False caso contrário
    # frame = a imagem capturada
    ret, frame = cap.read()

    # Se não conseguiu ler o frame, sai do loop
    if not ret:
        print("Camera nao funcionou")
        break
    
    # Espelhando a imagem horizontalmente (como um espelho)
    # Isso torna a experiência mais natural, como se você estivesse olhando no espelho
    frame = cv2.flip(frame, 1)

    # Convertendo o frame de BGR (formato do OpenCV) para RGB (formato do MediaPipe)
    # O OpenCV usa BGR por padrão, mas o MediaPipe precisa de RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Processando o frame com o detector de mãos
    # O MediaPipe analisa a imagem e retorna os landmarks detectados
    results = hands.process(rgb_frame)

    # Verificando se alguma mão foi detectada no frame
    if results.multi_hand_landmarks:
        # Iterando sobre cada mão detectada (pode ser mais de uma)
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Desenhando os landmarks e as conexões entre eles na imagem
            # Isso cria a visualização da "skeleton" da mão
            mp_drawing.draw_landmarks(
                frame,  # Imagem onde vamos desenhar
                hand_landmarks,  # Os pontos detectados da mão
                mp_hands.HAND_CONNECTIONS,  # Conexões entre os pontos (linhas)
                mp_drawing.DrawingSpec(color=(0, 255, 0),  # Cor verde para os pontos (BGR)
                                       thickness=2, circle_radius=2),  # Espessura e raio dos círculos
                mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)  # Cor azul para as linhas
            )

            # Extraindo os landmarks (pontos) da mão detectada
            # Cada landmark tem coordenadas x, y (normalizadas de 0 a 1) e z (profundidade)
            landmarks = hand_landmarks.landmark

            # ========================================================================
            # DETECÇÃO DE GESTOS - EXEMPLO: POLEGAR PARA CIMA
            # ========================================================================
            # Detectando se o polegar está levantado
            # landmarks[4] = ponta do polegar
            # landmarks[3] = base do polegar
            # Se a ponta do polegar está à direita (x maior) e acima (y menor) da base,
            # significa que o polegar está levantado
            if(landmarks[4].x > landmarks[3].x) & (landmarks[4].y < landmarks[3].y):
                msg = "Polegar"
            else:
                msg=""

            # ========================================================================
            # EXEMPLOS DE OUTROS GESTOS (COMENTADOS - DESCOMENTE PARA USAR)
            # ========================================================================
            # Detecção de "Mão Aberta": todos os dedos levantados
            # if ((landmarks[pontas_dedos[1]].y < landmarks[bases_dedos[1]].y) 
            # & (landmarks[pontas_dedos[2]].y < landmarks[bases_dedos[2]].y)
            # & (landmarks[pontas_dedos[3]].y < landmarks[bases_dedos[3]].y)
            # & (landmarks[pontas_dedos[4]].y < landmarks[bases_dedos[4]].y)):
            #     msg = "Mao aberta!"
            # else:
            #     # Detecção de "Sinal da Paz": indicador e médio levantados
            #     if ((landmarks[pontas_dedos[1]].y < landmarks[bases_dedos[1]].y)
            #     & (landmarks[pontas_dedos[2]].y < landmarks[bases_dedos[2]].y)
            #     & (landmarks[pontas_dedos[3]].y > landmarks[bases_dedos[3]].y)
            #     & (landmarks[pontas_dedos[4]].y > landmarks[bases_dedos[4]].y)):
            #         msg="Sinal da paz!"
            #     else: 
            #         # Detecção de "Rock in Roll": indicador e mindinho levantados
            #         if ((landmarks[pontas_dedos[1]].y < landmarks[bases_dedos[1]].y)
            #         & (landmarks[pontas_dedos[2]].y > landmarks[bases_dedos[2]].y)
            #         & (landmarks[pontas_dedos[3]].y > landmarks[bases_dedos[3]].y)
            #         & (landmarks[pontas_dedos[4]].y < landmarks[bases_dedos[4]].y)):
            #             msg = "Rock in Roll!"
            #         else: 
            #             msg = "Nenhum sinal detectado"

    # ============================================================================
    # EXIBIÇÃO DO RESULTADO NA TELA
    # ============================================================================
    # Adicionando texto na imagem para mostrar a mensagem detectada
    cv2.putText(frame, msg, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                 1, (0, 255, 0), 2)  # Texto verde, tamanho 1, espessura 2
    
    # Mostrando o frame processado em uma janela
    cv2.imshow("Reconhecimento de maos", frame)

    # Aguardando 1 milissegundo e verificando se a tecla 'q' foi pressionada
    # Se 'q' for pressionada, sai do loop
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ============================================================================
# FINALIZAÇÃO - LIBERANDO RECURSOS
# ============================================================================
# Liberando a câmera
cap.release()
# Fechando todas as janelas abertas pelo OpenCV
cv2.destroyAllWindows()


