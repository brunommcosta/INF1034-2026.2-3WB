import pygame, sys
import math
import random
from pygame.locals import QUIT

def desenhar_coracao(surface, x, y, tamanho, preenchido):

    if preenchido:
        cor = (230, 50, 100)
    else:
        cor = (200, 200, 200)

    pontos_coracao = [
        (x + tamanho//2, y + tamanho),
        (x, y + tamanho//3),
        (x + tamanho//6, y),
        (x + tamanho//2, y + tamanho//4),
        (x + tamanho*5//6, y),
        (x + tamanho, y + tamanho//3)
    ]

    pygame.draw.polygon(surface, cor, pontos_coracao)

def reiniciar_jogo():
    global hero_x, hero_y, direction
    global beijos, advertencias, aviso_tempo
    global game_over, game_won
    global vilao_x, vilao_y, vilao_direction
    global vilao_speed, vilao_andando, vilao_was_andando
    global ponto_alvo, vilao_tempo_parado, vilao_ja_viu
    global curr_frame, anim_time, running, was_running
    global npc_frame, npc_anim_time
    global vilao_frame, vilao_anim_time
    global beijar_pressionado
    global npc_objetivo

    # Jogador
    hero_x = lugar_x
    hero_y = lugar_y
    direction = Baixo

    # Beijos e advertências
    beijos = 0
    advertencias = 0
    aviso_tempo = 0

    # Estado do jogo
    game_over = False
    game_won = False
    beijar_pressionado = False

    # Vilão
    vilao_x = pontos[0][0]
    vilao_y = pontos[0][1]
    vilao_direction = pontos[0][2]
    vilao_speed = 1.5
    vilao_andando = True
    vilao_was_andando = True
    ponto_alvo = 1
    vilao_tempo_parado = 0
    vilao_ja_viu = False

    # Animações
    curr_frame = 0
    anim_time = 0
    running = False
    was_running = False

    npc_frame = 0
    npc_anim_time = 0

    vilao_frame = 0
    vilao_anim_time = 0

    npc_objetivo = random.randint(0, len(npcs) - 1)

def carregar_mapa():
    mapa = []

    with open("mapa.txt", "r") as arquivo:
        for linha in arquivo:
            linha = linha.strip()

            if linha:
                numeros = linha.split()
                linha_mapa = []

                for numero in numeros:
                    linha_mapa.append(int(numero))

                mapa.append(linha_mapa)

    return mapa


clock = pygame.time.Clock()

pygame.init()
screen = pygame.display.set_mode((800, 600))

escala = 2
som_beijo = pygame.mixer.Sound("beijo.wav")
som_empurrao = pygame.mixer.Sound("empurrao.wav")
idle_spritesheet = pygame.image.load("Bob_idle_anim_16x16.png")
run_spritesheet = pygame.image.load("Bob_run_16x16.png")
npc_spritesheet = pygame.image.load("Alex_idle_anim_16x16.png")

idle_spritesheet = pygame.transform.scale(idle_spritesheet,
    (idle_spritesheet.get_width() * escala, idle_spritesheet.get_height() * escala))
run_spritesheet = pygame.transform.scale(run_spritesheet,
    (run_spritesheet.get_width() * escala, run_spritesheet.get_height() * escala))
npc_spritesheet = pygame.transform.scale(npc_spritesheet,
    (npc_spritesheet.get_width() * escala, npc_spritesheet.get_height() * escala))

W = 16 * escala
H = 32 * escala
frames = 6

Direita = 0
Cima = 1
Esquerda = 2
Baixo = 3

corredor = 200
colunas_por_bloco = 2
fileiras = 3
espaco_x = 16
espaco_y = 32

largura_bloco = colunas_por_bloco * W + (colunas_por_bloco - 1) * espaco_x
altura_bloco = fileiras * H + (fileiras - 1) * espaco_y
bloco_esq_x = 400 - corredor//2 - largura_bloco
bloco_dir_x = 400 + corredor//2
inicio_y = (600 - altura_bloco)//2

mapa = carregar_mapa()

npcs = []

for linha in range(len(mapa)):
    for coluna in range(len(mapa[linha])):

        if mapa[linha][coluna] == 0:
            continue

        if coluna < 2:
            x = bloco_esq_x + coluna * (W + espaco_x)
        else:
            x = bloco_dir_x + (coluna - 3) * (W + espaco_x)

        y = inicio_y + linha * (H + espaco_y)

        if mapa[linha][coluna] == 2:
            lugar_x = x
            lugar_y = y

        elif mapa[linha][coluna] == 1:
            npcs.append((x, y))
npc_objetivo = random.randint(0, len(npcs) - 1)

hero_x = lugar_x
hero_y = lugar_y
direction = Baixo

hit_w = W * 3 // 4
hit_h = H // 2
hit_off_x = (W - hit_w)//2
hit_off_y = H - hit_h

npc_rects = []

for i in range(len(npcs)):
    npc_x, npc_y = npcs[i]

    npc_rects.append(
        pygame.Rect(
            npc_x + hit_off_x,
            npc_y + hit_off_y,
            hit_w,
            hit_h
        )
    )

npc_rects_obstaculos = npc_rects.copy()

beijos = 0
meta_beijos = 15
distancia_beijo = 40

mostrar_hitbox = False

speed = 3
running = False
was_running = False

curr_frame = 0
anim_time = 0

npc_frame = 0
npc_anim_time = 0

vilao_idle_spritesheet = idle_spritesheet.copy()
vilao_run_spritesheet = run_spritesheet.copy()
vilao_idle_spritesheet.fill((255, 110, 110), special_flags=pygame.BLEND_RGB_MULT)
vilao_run_spritesheet.fill((255, 110, 110), special_flags=pygame.BLEND_RGB_MULT)

margem_x = 40
margem_y = 20
esq_x = bloco_esq_x - W - margem_x
dir_x = bloco_dir_x + largura_bloco + margem_x
meio_x = (esq_x + dir_x)//2
cima_y = inicio_y - H - margem_y
baixo_y = inicio_y + altura_bloco + margem_y
meio_y = (cima_y + baixo_y)//2

pontos = [
    (esq_x, cima_y, Direita),
    (meio_x, cima_y, Baixo),
    (dir_x, cima_y, Esquerda),
    (dir_x, meio_y, Esquerda),
    (dir_x, baixo_y, Esquerda),
    (meio_x, baixo_y, Cima),
    (esq_x, baixo_y, Direita),
    (esq_x, meio_y, Direita),
]

vilao_x = pontos[0][0]
vilao_y = pontos[0][1]
vilao_speed = 1.5
vilao_direction = Direita
vilao_andando = True
vilao_was_andando = True
ponto_alvo = 1
vilao_tempo_parado = 0
tempo_observando = 2000
vilao_ja_viu = False
vilao_frame = 0
vilao_anim_time = 0

tolerancia_lugar = 16
advertencias = 0
aviso_tempo = 0
duracao_aviso = 3000
fonte = pygame.font.Font(None, 30)
fonte_grande = pygame.font.Font(None, 56)
game_over=False
game_won = False
beijar_pressionado = False

while True:
    beijar_pressionado = False

    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e and not game_over and not game_won:
                beijar_pressionado = True
        if game_over or game_won:
            if event.key==pygame.K_r:
                reiniciar_jogo()

    clock.tick(60)
    dt = clock.get_time()

    keys = pygame.key.get_pressed()
    keys = pygame.key.get_pressed()
    running = False
    dx = 0
    dy = 0

    if not game_over:
        if keys[pygame.K_RIGHT]:
            dx += speed
            direction = Direita
            running = True
        if keys[pygame.K_LEFT]:
            dx -= speed
            direction = Esquerda
            running = True
        if keys[pygame.K_UP]:
            dy -= speed
            direction = Cima
            running = True
        if keys[pygame.K_DOWN]:
            dy += speed
            direction = Baixo
            running = True

    hero_x += dx
    hero_rect = pygame.Rect(hero_x + hit_off_x, hero_y + hit_off_y, hit_w, hit_h)
    if hero_rect.collidelist(npc_rects_obstaculos) != -1:
        hero_x -= dx

    hero_y += dy
    hero_rect = pygame.Rect(hero_x + hit_off_x, hero_y + hit_off_y, hit_w, hit_h)
    if hero_rect.collidelist(npc_rects_obstaculos) != -1:
        hero_y -= dy

    if not game_over and not game_won and beijar_pressionado:
        for i in range(len(npcs)):

            npc_x, npc_y = npcs[i]

            # Centro do jogador e do NPC
            hero_centro_x = hero_x + W // 2
            hero_centro_y = hero_y + H // 2

            npc_centro_x = npc_x + W // 2
            npc_centro_y = npc_y + H // 2

            # Calcula a distância entre eles
            dx = hero_centro_x - npc_centro_x
            dy = hero_centro_y - npc_centro_y

            distancia = math.hypot(dx, dy)

            if distancia < distancia_beijo:

                if i == npc_objetivo:
                    # NPC correto: ganha um beijo
                    if beijos < meta_beijos:
                        som_beijo.play()
                        beijos += 1

                        if beijos >= meta_beijos:
                            game_won = True

                else:
                    # NPC errado: empurra o jogador
                    som_empurrao.play()
                    if distancia != 0:
                        hero_x += (dx / distancia) * 100
                        hero_y += (dy / distancia) * 100
                    else:
                        hero_y += 25

                    # Atualiza a hitbox do jogador
                    hero_rect = pygame.Rect(
                        hero_x + hit_off_x,
                        hero_y + hit_off_y,
                        hit_w,
                        hit_h
                    )

                break

        npc_x, npc_y = npcs[npc_objetivo]
    npc_x, npc_y = npcs[npc_objetivo]
        # Área de interação ao redor do NPC objetivo
    area_interacao = npc_rects[npc_objetivo].inflate(12, 12)

    encostando_objetivo = hero_rect.colliderect(area_interacao)

    area_interacao = npc_rects[npc_objetivo].inflate(12, 12)

    encostando_objetivo = hero_rect.colliderect(area_interacao)
    hero_centro_x = hero_x + W//2
    hero_centro_y = hero_y + H//2

    npc_centro_x = npc_x + W//2
    npc_centro_y = npc_y + H//2

    distancia = ((hero_centro_x - npc_centro_x)**2 +
                (hero_centro_y - npc_centro_y)**2)**0.5

    pode_beijar = distancia < distancia_beijo

    if running != was_running:
        curr_frame = 0
        anim_time = 0
    was_running = running

    anim_time = anim_time + dt
    anim_time_sec = anim_time/1000

    if running:
        frame_interval = 0.1
    else:
        frame_interval = 0.2
    if anim_time_sec > frame_interval:
        curr_frame = curr_frame + 1
        if curr_frame > frames - 1:
            curr_frame = 0
        anim_time = 0

    npc_anim_time = npc_anim_time + dt
    if npc_anim_time/1000 > 0.2:
        npc_frame = npc_frame + 1
        if npc_frame > frames - 1:
            npc_frame = 0
        npc_anim_time = 0

    if aviso_tempo > 0:
        aviso_tempo = aviso_tempo - dt

    if vilao_andando:
        alvo_x = pontos[ponto_alvo][0]
        alvo_y = pontos[ponto_alvo][1]
        dist_x = alvo_x - vilao_x
        dist_y = alvo_y - vilao_y

        if dist_x != 0:
            passo = min(vilao_speed, abs(dist_x))
            if dist_x > 0:
                vilao_x += passo
                vilao_direction = Direita
            else:
                vilao_x -= passo
                vilao_direction = Esquerda
        elif dist_y != 0:
            passo = min(vilao_speed, abs(dist_y))
            if dist_y > 0:
                vilao_y += passo
                vilao_direction = Baixo
            else:
                vilao_y -= passo
                vilao_direction = Cima
        else:
            vilao_andando = False
            vilao_tempo_parado = 0
            vilao_ja_viu = False
            vilao_direction = pontos[ponto_alvo][2]
    else:
        vilao_tempo_parado = vilao_tempo_parado + dt

        if not vilao_ja_viu:
            if abs(hero_x - lugar_x) > tolerancia_lugar or abs(hero_y - lugar_y) > tolerancia_lugar:
                vilao_ja_viu = True
                advertencias = advertencias + 1
                aviso_tempo = duracao_aviso
            if encostando_objetivo:
                game_over=True

            if advertencias >= 3:
                game_over = True
        if vilao_tempo_parado >= tempo_observando:
            vilao_andando = True
            ponto_alvo = (ponto_alvo + 1) % len(pontos)
            vilao_speed=vilao_speed+0.05

    if vilao_andando != vilao_was_andando:
        vilao_frame = 0
        vilao_anim_time = 0
    vilao_was_andando = vilao_andando

    vilao_anim_time = vilao_anim_time + dt
    if vilao_andando:
        vilao_intervalo = 0.1
    else:
        vilao_intervalo = 0.2
    if vilao_anim_time/1000 > vilao_intervalo:
        vilao_frame = vilao_frame + 1
        if vilao_frame > frames - 1:
            vilao_frame = 0
        vilao_anim_time = 0

    if game_over or game_won:
        vilao_andando=False
        advertencias=advertencias
        if game_won:
            game_over=False
            aviso_tempo=0
    screen.fill((255, 255, 255))
    # Medidor de beijos
    for i in range(meta_beijos):
        x = 20 + i * 38
        y = 535

        desenhar_coracao(screen,x,y,30,i < beijos)

    for i in range(len(npcs)):
        npc_x, npc_y = npcs[i]
        npc_col = Baixo * frames + (npc_frame + i) % frames
        screen.blit(npc_spritesheet, (npc_x, npc_y),
                    (W * npc_col, 0, W, H))

    npc_x, npc_y = npcs[npc_objetivo]

    vilao_col = vilao_direction * frames + vilao_frame
    if vilao_andando:
        screen.blit(vilao_run_spritesheet, (vilao_x, vilao_y),
                    (W * vilao_col, 0, W, H))
    else:
        screen.blit(vilao_idle_spritesheet, (vilao_x, vilao_y),
                    (W * vilao_col, 0, W, H))

    frame_col = direction * frames + curr_frame
    if running:
        screen.blit(run_spritesheet, (hero_x, hero_y),
                    (W * frame_col, 0, W, H))
    else:
        screen.blit(idle_spritesheet, (hero_x, hero_y),
                    (W * frame_col, 0, W, H))

    if aviso_tempo > 0:
        exclamacao = fonte_grande.render("!", True, (220, 0, 0))
        screen.blit(exclamacao, (vilao_x + W//2 - exclamacao.get_width()//2, vilao_y - 30))

    if game_over:
        texto_derrota = fonte_grande.render("GAME OVER", True, (220, 0, 0))
        texto_sub = fonte.render("Voce recebeu muitas advertencias!", True, (0, 0, 0))

        screen.blit(texto_derrota,
            (400 - texto_derrota.get_width()//2, 250))

        screen.blit(texto_sub,
            (400 - texto_sub.get_width()//2, 310))
    if game_won:
        texto_vitoria = fonte_grande.render(
            "VOCE CONQUISTOU SEU AMOR!",
            True,
            (220, 50, 100)
        )
        screen.blit(
            texto_vitoria,
            (400 - texto_vitoria.get_width()//2, 250)
        )
    if game_over or game_won:
        texto_reiniciar = fonte.render(
            "Aperte R para jogar novamente",
            True,
            (0, 0, 0)
        )

        screen.blit(
            texto_reiniciar,
            (400 - texto_reiniciar.get_width()//2, 370)
        )
    pygame.display.update()
