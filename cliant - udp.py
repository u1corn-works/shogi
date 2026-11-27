#将棋　クライアント(Player)
import socket
import sys
import time

PORT = 50000
BUFSIZE = 1024

sckt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
IPaddr = "127.0.0.1"


#サーバーとの接続
try:
    sckt.connect((IPaddr,PORT))
except:
    print("接続できませんので、プログラムを終了します")
    sys.exit()

msg = "まず、あなたの名前を入力してください。："
my_name = input(msg)
print("「",my_name,"」さん。こんばんは。")
sckt.send(my_name.encode("utf-8"))

opponent_name = sckt.recv(BUFSIZE)#相手の"my_name"の受信待ち
i = 0
while True:
    if i != 0:
        msg = sckt.recv(BUFSIZE)#"勝負がつかなかったので、もう一度"の受信待ち
        print(msg.decode("utf-8"),end="")

    i += 1
    msg = sckt.recv(BUFSIZE)#"先手後手を決めるじゃんけんです。"の受信待ち
    print(msg.decode("utf-8"))
    msg = sckt.recv(BUFSIZE)#"グーかチョキかパーを入力してください。"の受信待ち
    
    hand = input(msg.decode("utf-8")) #グーかチョキかパーを入力
    sckt.send(hand.encode("utf-8"))
    msg = sckt.recv(BUFSIZE)#相手の手の受信待ち
    print("「",opponent_name.decode("utf-8"),"」さんは",msg.decode("utf-8"),"を出しました。")
    
    Sente_Gote = sckt.recv(BUFSIZE)#勝負結果の受信待ち
    Sente_Gote = Sente_Gote.decode()
    print(Sente_Gote)

    j = sckt.recv(BUFSIZE)#jの受信待ち
    if int(j) != 0:break





#ここまでがじゃんけん
#ここからが将棋

import tkinter
import glob
import pickle
import threading


img = [0] * 200

Board = [
    [-70, 0, -80, 0, 0, 0, 80, 0 ,70],
    [-60, -30, -80, 0, 0, 0, 80, 20, 60],
    [-50, 0, -80, 0, 0, 0, 80, 0 , 50],
    [-40, 0, -80, 0, 0, 0, 80, 0, 40],
    [-10, 0, -80, 0, 0, 0, 80, 0, 10],
    [-40, 0, -80, 0, 0, 0, 80, 0, 40],
    [-50, 0, -80, 0, 0, 0, 80, 0 , 50],
    [-60, -20, -80, 0, 0, 0, 80, 30, 60],
    [-70, 0, -80, 0, 0, 0, 80, 0 ,70],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],  #先手の持ち駒の枚数
    [0, 0, 0, 0, 0, 0, 0, 0, 0],  #玉,飛,角,金,銀,桂,香,歩の順番
    [0, 0, 0, 0, 0, 0, 0, 0, 0]   #後手の持ち駒の枚数
]


def Display(Turn,Board,Sente_Gote): #盤面の表示
    if Turn == 0:
        if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
            canvas.create_image(250, 253, image=img[1], tag="board")
        elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
            canvas.create_image(250, 253, image=img[2], tag="board")
    else:
        canvas.delete("piece")
    count = 0
    for j in range(9): #盤上の駒の表示
        for k in range(9):
            Number = 0
            if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
                Number = Board[j][k]
                Number = int(Number)
            elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
                Number = Board[8-j][8-k]
                Number = int(Number)
                Number = Number * -1
            if Number != 0:
                count += 1
                if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
                    canvas.create_image(436.2-j*46.4, k*49.3+55, image=img[Number], tag="piece")
                elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
                    canvas.create_image(436.2-j*46.4, k*49.3+58, image=img[Number], tag="piece")
                
    for j in range(8): #自分(先手)の持ち駒の表示
        Number = (j + 1) * 10
        c = 0
        if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
                c = Board[10][j]
                c = int(c)
        elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
            c = Board[12][j]
            c = int(c)
        if c != 0:
            for k in range(c):
                count += 1
                if j == 0:canvas.create_image(520, 320, image=img[Number], tag="piece")        #玉
                elif j == 1:canvas.create_image(520, 380+15*k, image=img[Number], tag="piece") #飛
                elif j == 2:canvas.create_image(520, 450+15*k, image=img[Number], tag="piece") #角
                elif j == 3:canvas.create_image(570, 320+15*k, image=img[Number], tag="piece") #金
                elif j == 4:canvas.create_image(570, 420+15*k, image=img[Number], tag="piece") #銀
                elif j == 5:canvas.create_image(620, 320+15*k, image=img[Number], tag="piece") #桂
                elif j == 6:canvas.create_image(620, 420+15*k, image=img[Number], tag="piece") #香
                elif j == 7:
                    if c < 11:canvas.create_image(670, 317+15*k, image=img[Number], tag="piece") #歩(枚数が少ないとき)
                    else:canvas.create_image(670, 317+9.1*k, image=img[Number], tag="piece") #歩
                else:print("Error1")
                
    for j in range(8): #相手(後手)の持ち駒の表示
        Number = (j + 1) * -10
        if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
                c = Board[12][j]
                c = int(c)
        elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
            c = Board[10][j]
            c = int(c)
        if c != 0:
            for k in range(c):
                count += 1
                if j == 0:canvas.create_image(520, 185, image=img[Number], tag="piece")        #玉
                elif j == 1:canvas.create_image(520, 125-15*k, image=img[Number], tag="piece") #飛
                elif j == 2:canvas.create_image(520, 55-15*k, image=img[Number], tag="piece") #角
                elif j == 3:canvas.create_image(570, 185-15*k, image=img[Number], tag="piece") #金
                elif j == 4:canvas.create_image(570, 85-15*k, image=img[Number], tag="piece") #銀
                elif j == 5:canvas.create_image(620, 185-15*k, image=img[Number], tag="piece") #桂
                elif j == 6:canvas.create_image(620, 85-15*k, image=img[Number], tag="piece") #香
                elif j == 7:
                    if c < 11:canvas.create_image(670, 185-15*k, image=img[Number], tag="piece") #歩(枚数が少ないとき)
                    else:canvas.create_image(670, 185-9.1*k, image=img[Number], tag="piece") #歩
                else:print("Error2")


move_number = ["1","2","3","4","5","6","7","8","9"]
move_word = ["玉","飛","角","金","銀","桂","香","歩","龍","馬","と","成"]
        
def Input_Correct(move,move_number,move_word): #入力が正しいなら1を、正しくないなら0を返す
    if len(move)==4 or len(move)==8 or len(move)==9:
        mov = [0]*10#len(move) #合っていたら1にする
        for k in range(9):
            if move[0] == move_number[k]:mov[0]=1
            if move[1] == move_number[k]:mov[1]=1
                            
        if len(move)==4:#入力が4文字(～打)の場合
            for k in range(8):
                if move[2] == move_word[k]:mov[2]=1
            if move[3] == "打":mov[3]=1
        else:
            if move[2] == "-" and move[3] == "-" and move[4] == ">":
                mov[2] = 1
                mov[3] = 1
                mov[4] = 1
                for k in range(9):
                    if move[5] == move_number[k]:mov[5]=1
                    if move[6] == move_number[k]:mov[6]=1
            if len(move)==8: #入力に成の含まれていない場合
                for k in range(12):
                    if move[7] == move_word[k]:mov[7]=1
            elif len(move)==9: #入力に成の含まれている場合
                for k in range(12):
                    if move[7] == move_word[k]:mov[7]=1
                    if move[8] == move_word[k]:mov[8]=1
        for k in range(len(move)):
            if mov[k] != 1:return 0
    else:
        return 0
    
    return 1


def Thread0(Board): #送受信スレッド
    while True:
        #msg("あなたの手を入力してください。")の受信
        #または、"駒の動きが間違っています。もう一度あなたの手を入力してください。"の受信
        #または、msg_winnerの受信
        msg = sckt.recv(BUFSIZE)
        
        Board_dumps = sckt.recv(BUFSIZE) #Boardの受信
        Board = pickle.loads(Board_dumps)

        Display(1,Board,Sente_Gote)
        root.update()
        
        #あなたの手を入力してください。または msg_winnerの表示
        if msg.decode("utf-8") == "先手の勝利！" or msg.decode("utf-8") == "後手の勝利！":
            print("")
            print(msg.decode("utf-8"))
            print("")
            break
        while True:
            move = input(msg.decode("utf-8"))
            TF = Input_Correct(move,move_number,move_word)
            if TF == 0:
                print("入力ミスです。入力し直してください。")
            else:break
        sckt.send(move.encode("utf-8"))
        
        msg2 = sckt.recv(BUFSIZE) #msg2の受信
        
        Board_dumps = sckt.recv(BUFSIZE) #Boardの受信
        Board = pickle.loads(Board_dumps)
        
        if msg2.decode("utf-8") == "駒の動きが間違っています。もう一度、":
            print(msg2.decode("utf-8"))
        elif msg2.decode("utf-8") == "駒の動きが合っていました。駒を動かします。":
            Display(1,Board,Sente_Gote)
            root.update()

    if msg.decode("utf-8") == "先手の勝利！":
        if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
            print("あなたが勝ちました！！！！！")
        elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
            print("あなたは負けました・・・・・・・・・・・")
    elif msg.decode("utf-8") == "後手の勝利！":
        if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
            print("あなたは負けました・・・・・・・・・・・")
        elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
            print("あなたが勝ちました！！！！！")
        
       
print("")
print("～ルールと入力方法～")
print("")
print("この将棋ゲームでは、文字で駒の移動を入力します。")
print("玉将:玉　飛車:飛　龍王: 龍　角行:角　龍馬:馬　金将:金　銀将:銀　成銀:成銀　桂馬:桂　成桂:成桂　香車:香　歩兵:歩　と金:と　")
print("2七の歩を2六歩としたい時は、「 27-->26歩 」と入力します。")
print("成る場合は「 88-->22角成 」のように入力します。")
print("成らない場合は「 88-->22角 」のように入力します。")
print("持ち駒を使う場合は、「 23歩打 」のように入力します。")
print("")
print("・千日手可　・相入玉可　・打ち歩詰め可　・二歩不可　・行き場のない駒不可")
print("・詰んだとしてもどちらかの玉が捕まるまで続行します。")
print("")
print("～～～～～～～～～～～～～～～～～～～～")
print("")



global root
global canvas
root = tkinter.Tk()

if Sente_Gote == "あなたの勝ちです。あなたは先手になりました。":
    root.title("将棋 先手盤")
elif Sente_Gote == "あなたの負けです。あなたは後手になりました。":
    root.title("将棋 後手盤")
else:print("Error")

canvas = tkinter.Canvas(root, width=700, height=500, bg="white")
canvas.pack()

files = glob.glob("./image/*.png")

i = 0
for fname in files:
    target = "\\"
    index = files[i].find(target)
    fname_number = files[i][index+1:]
    target2 = ".png"
    index = fname_number.find(target2)
    fname_number = fname_number[:index]
    target3 = "B"
    index = fname_number.find(target3)
    if fname_number[index+1] != "_":
        i += 1
        img[int(fname_number)] = tkinter.PhotoImage(file=fname)
    else:break
                        
img[1] = tkinter.PhotoImage(file=".\image\B_将棋盤＿先手目線.png") 
img[2] = tkinter.PhotoImage(file=".\image\B_将棋盤＿後手目線.png")
img[3] = tkinter.PhotoImage(file=".\image\B_駒台1.png")
img[4] = tkinter.PhotoImage(file=".\image\B_駒台2.png")
canvas.create_image(595, 111, image=img[3], tag="board")
canvas.create_image(595, 392, image=img[4], tag="board")
                    
Display(0,Board,Sente_Gote)
root.update()

                    
Th0 = threading.Thread(target=Thread0,args=(Board,)) #送受信
Th0.start()

root.mainloop()

Th0.join()

print("プログラム終了")
    
sckt.close()
