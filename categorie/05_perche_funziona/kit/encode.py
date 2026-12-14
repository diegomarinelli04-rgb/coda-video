# Impostazioni video "master" per i social (Instagram, TikTok, YouTube): un solo file di alta qualità.
# - matrice colore bt709 corretta (niente colori sbiaditi), 1080x1920, 30 fps
# - grana leggerissima (invisibile) che impedisce le "bande" sugli sfondi scuri sfumati quando TikTok ricomprime
# - bitrate alto: la piattaforma ricomprime partendo da un file pulito
VF = 'scale=out_color_matrix=bt709:out_range=tv,noise=alls=2:allf=t,format=yuv420p'
ENC = ['-vf', VF, '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-tune', 'animation',
       '-x264-params', 'aq-mode=3', '-profile:v', 'high', '-level', '4.2', '-g', '60',
       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
       '-movflags', '+faststart']
