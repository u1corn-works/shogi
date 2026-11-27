#将棋　サーバー
import socket
import sys
import random
import time

PORT = 50000
BUFSIZE = 1024


def HAND_NUMBER (HAND): #1ならグー、2ならチョキ、3ならパーに変換する。どれでもなければ100
    if HAND.decode("utf-8") == "グー":hand_number=1
    elif HAND.decode("utf-8") == "チョキ":hand_number=2
    elif HAND.decode("utf-8") == "パー":hand_number=3
    else: hand_number=100
    return hand_number


def JANKEN(client_name_A,client_name_B,IPaddr_A,IPaddr_B):
    msg2 = "先攻後攻を決めるじゃんけんです。"
    sckt.sendto(msg2.encode("utf-8"), IPaddr_A)

    msg = "グーかチョキかパーを入力してください。："
    
    sckt.sendto(msg.encode("utf-8"), IPaddr_A)
    client_hand_A, IPaddr_A = sckt.recvfrom(BUFSIZE)
    print(client_name_A.decode("utf-8"), "さんは",client_hand_A.decode("utf-8"),"を出しました。")
    client_hand_number_A = HAND_NUMBER(client_hand_A)

    sckt.sendto(msg2.encode("utf-8"), IPaddr_B)
    sckt.sendto(msg.encode("utf-8"), IPaddr_B)
    client_hand_B, IPaddr_B = sckt.recvfrom(BUFSIZE)
    print(client_name_B.decode("utf-8"), "さんは",client_hand_B.decode("utf-8"),"を出しました。")
    client_hand_number_B = HAND_NUMBER(client_hand_B)

    sckt.sendto(client_hand_B, IPaddr_A)#AにBの手を送る
    sckt.sendto(client_hand_A, IPaddr_B)#BにAの手を送る

    #judge=0なら引き分け、=1ならAの勝ち、=2ならBの勝ち、=-100ならAの入力ミス、=-200ならBの入力ミス
    if client_hand_number_A == client_hand_number_B:judge=0
    elif client_hand_number_A == (client_hand_number_B-1):judge=1
    elif client_hand_number_A == (client_hand_number_B+2):judge=1
    elif client_hand_number_A == (client_hand_number_B+1):judge=2
    elif client_hand_number_A == (client_hand_number_B-2):judge=2
    elif client_hand_number_A == 100:judge=-100
    elif client_hand_number_B == 100:judge=-200
    else: print("Error")

    global msg_A
    global msg_B
    
    if judge == 0:
        msg_A = "引き分けです。"
        msg_B = "引き分けです。"
        sckt.sendto(msg_A.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg_B.encode("utf-8"), IPaddr_B)
        return 0
    elif judge == 1:
        msg_A = "あなたの勝ちです。あなたは先手になりました。"
        msg_B = "あなたの負けです。あなたは後手になりました。"
        sckt.sendto(msg_A.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg_B.encode("utf-8"), IPaddr_B)
        return 1
    elif judge == 2:
        msg_A = "あなたの負けです。あなたは後手になりました。"
        msg_B = "あなたの勝ちです。あなたは先手になりました。"
        sckt.sendto(msg_A.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg_B.encode("utf-8"), IPaddr_B)
        return 2
    elif judge == -100:
        msg_A = "グーかチョキかパーで入力してくださいね？？"
        msg_B = "相手が手を正しく入力しませんでした。"
        sckt.sendto(msg_A.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg_B.encode("utf-8"), IPaddr_B)
        return 0
    elif judge == -200:
        msg_A = "相手が手を正しく入力しませんでした。"
        msg_B = "グーかチョキかパーで入力してくださいね？？"
        sckt.sendto(msg_A.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg_B.encode("utf-8"), IPaddr_B)
        return 0
    else: print("Error")


#通信用ソケット(IPv4,TCP)
sckt = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sckt.bind(("", PORT))#接続する
#listenなど不要

print("プレイヤーからの接続待ち中……")
client_name_A, IPaddr_A = sckt.recvfrom(BUFSIZE)
print("「",client_name_A.decode("utf-8"),"」さんが接続しました。")

print("もう一人のプレイヤーからの接続待ち中……")
client_name_B, IPaddr_B = sckt.recvfrom(BUFSIZE)
print("「",client_name_B.decode("utf-8"),"」さんが接続しました。")

sckt.sendto(client_name_B, IPaddr_A)   #client_name_Bはすでにencodeされているのでそのまま送る
sckt.sendto(client_name_A, IPaddr_B)

i = 0
while True:
    if i != 0:
        msg = "勝負がつかなかったので、もう一度 "
        sckt.sendto(msg.encode("utf-8"), IPaddr_A)
        sckt.sendto(msg.encode("utf-8"), IPaddr_B)

    i += 1
    j = JANKEN(client_name_A,client_name_B,IPaddr_A,IPaddr_B)
    print("状態",j,"。")
    sckt.sendto(str(j).encode("utf-8"), IPaddr_A)
    sckt.sendto(str(j).encode("utf-8"), IPaddr_B)
    if j != 0:break





#ここまでがじゃんけん
#ここからが将棋

import pickle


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


msg_winner = "未決着のため勝者はまだいない。"

def Extract_Move(client_move): #文字列から情報を抽出
    global MOVE
    #[移動前の筋目,移動前の段目,移動後の筋目,移動後の段目,駒の名前,成or打]
    MOVE = [-1, -1,-1,-1,"HOGE","HOGE"] 

    MOVE[0] = int(client_move[0]) #移動前の筋目(1から9で管理)
    MOVE[1] = int(client_move[1])  #移動前の段目(1から9で管理)
    if client_move[-1] == "打":
        if len(client_move) != 4:MOVE[5] = "入力間違い1"
        MOVE[2] = int(client_move[0]) #打つ筋目(1から9で管理)
        MOVE[3] = int(client_move[1]) #打つ段目(1から9で管理)
        if client_move[2] == "玉":MOVE[4]=10#駒の名前を数値に
        elif client_move[2] == "飛":MOVE[4]=20
        elif client_move[2] == "角":MOVE[4]=30
        elif client_move[2] == "金":MOVE[4]=40
        elif client_move[2] == "銀":MOVE[4]=50
        elif client_move[2] == "桂":MOVE[4]=60
        elif client_move[2] == "香":MOVE[4]=70
        elif client_move[2] == "歩":MOVE[4]=80
        else:MOVE[5] = "入力間違い2"
        MOVE[5] = "打"

        print(MOVE[0],MOVE[1],MOVE[2],MOVE[3],MOVE[4],MOVE[5])
        return
    
    target = "-->"
    index = client_move.find(target)
    if index == -1: #-->がない場合
        MOVE[5] = "入力間違い3"
        return
    before = client_move[:index] #-->の前後で分割
    if len(before) != 2:MOVE[5] = "入力間違い4"
    after = client_move[index+3:]
    if not((len(after) == 3) or (len(after) == 4)):MOVE[5] = "入力間違い5"
    MOVE[2] = int(after[0]) #打つ筋目
    MOVE[3] = int(after[1]) #打つ段目
    if after[-1] == "成":
        MOVE[5] = "成"
        index = after[2:3]
    elif after[2:] == "":MOVE[5] = "入力間違い6"
    else:
        index = after[2:]
        #MOVE[4] = after[2:] #駒の名前
    if index == "玉":MOVE[4]=10#駒の名前を数値に
    elif index == "飛":MOVE[4]=20
    elif index == "龍":MOVE[4]=21
    elif index == "角":MOVE[4]=30
    elif index == "馬":MOVE[4]=31
    elif index == "金":MOVE[4]=40
    elif index == "銀":MOVE[4]=50
    elif index == "成銀":MOVE[4]=51
    elif index == "桂":MOVE[4]=60
    elif index == "成桂":MOVE[4]=61
    elif index == "香":MOVE[4]=70
    elif index == "成香":MOVE[4]=71
    elif index == "歩":MOVE[4]=80
    elif index == "と":MOVE[4]=81
    
    print(MOVE[0],MOVE[1],MOVE[2],MOVE[3],MOVE[4],MOVE[5])
    return


def Motion_Correctness_Decision(): #駒の動きが正しいなら1を、正しくないなら0を返す
    tf = 0
    if MOVE[5] == "入力間違い":return 5
    if not(1 <= MOVE[0] <= 9)and(1 <= MOVE[1] <= 9)and(1 <= MOVE[2] <= 9)and(1 <= MOVE[3] <= 9):return 6
    if ((MOVE[5] != "打")and((MOVE[0] == MOVE[2])and(MOVE[1] == MOVE[3]))):return 7 #移動していないとダメ
    
    if Turn == "S":
        if Board[MOVE[0]-1][MOVE[1]-1] < 0:return 8 #自分の駒以外は動かせない
        if MOVE[5] == "打":
            if Board[10][(MOVE[4]//10)-1] == 0:return 9 #持ち駒を使うなら、もってないとダメ
            if (Board[MOVE[2]-1][MOVE[3]-1] < 0):return 10 #打の場合、移動位置に敵の駒がいてもダメ
        elif Board[MOVE[0]-1][MOVE[1]-1] != MOVE[4]:return 11 #移動前に移動させる駒がないとダメ
    elif Turn == "G":
        if Board[MOVE[0]-1][MOVE[1]-1] > 0:return 12 #自分の駒以外は動かせない
        if MOVE[5] == "打":
            if Board[12][(MOVE[4]//10)-1] == 0:return 13 #持ち駒を使うなら、もってないとダメ
            if (Board[MOVE[2]-1][MOVE[3]-1] > 0):return 14 #打の場合、移動位置に敵の駒がいてもダメ
        elif Board[MOVE[0]-1][MOVE[1]-1] != MOVE[4]*-1:return 15 #移動前に移動させる駒がないとダメ
            
    if ((Turn == "S")and(Board[MOVE[2]-1][MOVE[3]-1] > 0)):return 16 #移動位置に自分の駒がいるか
    elif ((Turn == "G")and(Board[MOVE[2]-1][MOVE[3]-1] < 0)):return 17

    #成れる位置か、成れる駒かどうか
    if MOVE[5] == "成":
        P = Promote_Check()
        if P == 0:return 18
        elif P == 1:MOVE[4] += 1
        
        
    #駒ごとに、動きとして正しいかどうか。正しいなら1、正しくないなら0が返る
    if MOVE[4]==10:return King()  
    elif MOVE[4]==20:tf =  Rook()
    elif MOVE[4]==21:tf =  Promoted_Rook()
    elif MOVE[4]==30:tf =  Bishop()
    elif MOVE[4]==31:tf =  Promoted_Bishop()
    elif (MOVE[4]==40)or(MOVE[4]==51)or(MOVE[4]==61)or(MOVE[4]==71)or(MOVE[4]==81):return Gold()
    elif MOVE[4]==50:return Silver()
    elif MOVE[4]==60:return Knight()
    elif MOVE[4]==70:tf =  Lance()
    elif MOVE[4]==80:return Pawn()
    else: print("Error")
    if tf == 1:
        print("Warp_Checkしています。")
        return Warp_Check()
    else:print("tf=",tf)
    
    return 20


def King(): #玉
    d1 = MOVE[0] - MOVE[2]
    if (-1 <= d1 <= 1):
        d2 = MOVE[1] - MOVE[3]
        if(-1 <= d2 <= 1):return 1 #縦横の移動がそれぞれ1以下
        
    return 0

def Rook(): #飛
    if MOVE[5] == "打":return 1 #打なら容赦なくreturn 1
        
    if MOVE[0] == MOVE[2]:return 1 #縦に進む
    if MOVE[1] == MOVE[3]:return 1 #横に進む

    return 0
    
def Promoted_Rook(): #龍
    if MOVE[5] == "打":return 0 #打なら容赦なくreturn 0
    
    d1 = MOVE[0] - MOVE[2]
    if (-1 <= d1 <= 1):
        d2 = MOVE[1] - MOVE[3]
        if(-1 <= d2 <= 1):return 1 #縦横の移動がそれぞれ1以下
        
    if MOVE[0] == MOVE[2]:return 1 #縦に進む
    if MOVE[1] == MOVE[3]:return 1 #横に進む

    return 0

def Bishop(): #角
    if MOVE[5] == "打":return 1 #打なら容赦なくreturn 1
    
    for j in range(1, 9):
        if MOVE[0] == MOVE[2] + j: #右にj進む
            if MOVE[1] == MOVE[3] + j:return 1 #上にj進む
            elif MOVE[1] == MOVE[3] - j:return 1 #下にj進む
        elif MOVE[0] == MOVE[2] - j: #左にj進む
            if MOVE[1] == MOVE[3] + j:return 1 #上にj進む
            elif MOVE[1] == MOVE[3] - j:return 1 #下にj進む
            
    return 0

def Promoted_Bishop(): #馬
    if MOVE[5] == "打":return 0 #打なら容赦なくreturn 0
    
    d1 = MOVE[0] - MOVE[2]
    if (-1 <= d1 <= 1):
        d2 = MOVE[1] - MOVE[3]
        if(-1 <= d2 <= 1):return 1 #縦横の移動がそれぞれ1以下
        
    for j in range(1, 9):
        if MOVE[0] == MOVE[2] + j: #右にj進む
            if MOVE[1] == MOVE[3] + j:return 1 #上にj進む
            elif MOVE[1] == MOVE[3] - j:return 1 #下にj進む
        elif MOVE[0] == MOVE[2] - j: #左にj進む
            if MOVE[1] == MOVE[3] + j:return 1 #上にj進む
            elif MOVE[1] == MOVE[3] - j:return 1 #下にj進む
            
    return 0

def Gold(): #金、成駒
    if MOVE[5] == "打":
        if MOVE[4] != 40:return 1 #金打なら容赦なくreturn 1
        else:return 0 #成駒打なら容赦なくreturn 0
    #十字の移動(先後)
    if MOVE[0] == MOVE[2]: 
        if MOVE[1] == MOVE[3] + 1:return 1 #上に1つ進む
        elif MOVE[1] == MOVE[3] - 1:return 1 #下に1つ進む
    elif MOVE[1] == MOVE[3]:
        if MOVE[0] == MOVE[2] + 1:return 1 #右に1つ進む
        elif MOVE[0] == MOVE[2] - 1:return 1 #左に1つ進む

    elif Turn == "S":
        if (MOVE[0] == MOVE[2] + 1)and(MOVE[1] == MOVE[3] + 1):return 1 #右上に1つ進む
        elif (MOVE[0] == MOVE[2] - 1)and(MOVE[1] == MOVE[3] + 1):return 1 #左上に1つ進む
    elif Turn == "G":
        if (MOVE[0] == MOVE[2] + 1)and(MOVE[1] == MOVE[3] - 1):return 1 #右下に1つ進む
        elif (MOVE[0] == MOVE[2] - 1)and(MOVE[1] == MOVE[3] - 1):return 1 #左下に1つ進む
        
    return 0

def Silver(): #銀
    if MOVE[5] == "打":return 1 #打なら容赦なくreturn 1
    
    #×字の移動(先後)
    if MOVE[0] == MOVE[2] + 1: #右に進む
        if MOVE[1] == MOVE[3] + 1:return 1 #右上に1つ進む
        elif MOVE[1] == MOVE[3] - 1:return 1 #右下に1つ進む
    elif MOVE[0] == MOVE[2] - 1: #左に進む
        if MOVE[1] == MOVE[3] + 1:return 1 #左上に1つ進む
        elif MOVE[1] == MOVE[3] - 1:return 1 #左下に1つ進む

    if (MOVE[0] == MOVE[2]):
        if Turn == "S":
            if MOVE[1] == MOVE[3] + 1:return 1 #上に進む
        elif Turn == "G":
            if MOVE[1] == MOVE[3] - 1:return 1 #下に進む
        
    return 0

def Knight(): #桂
    if Turn == "S" and MOVE[5] != "成":
        if ((MOVE[3] == 1) or (MOVE[3] == 2)):return 0 #行き場のない駒はNG
    elif Turn == "G" and MOVE[5] != "成":
        if ((MOVE[3] == 9) or (MOVE[3] == 8)):return 0 #行き場のない駒はNG

    if MOVE[5] == "打":return 1

    if Turn == "S":
        if MOVE[1] == MOVE[3] + 2: #上に2つ進む
            if MOVE[0] == MOVE[2] + 1:return 1 #上に2つ、右に1つ進む
            elif MOVE[0] == MOVE[2] - 1:return 1 #上に2つ、左に1つ進む
    elif Turn == "G":
        if MOVE[1] == MOVE[3] - 2: #下に2つ進む
            if MOVE[0] == MOVE[2] + 1:return 1 #下に2つ、右に1つ進む
            elif MOVE[0] == MOVE[2] - 1:return 1 #下に2つ、左に1つ進む
        
    return 0

def Lance(): #香
    if MOVE[5] == "打":
        print("1")
        if Turn == "S":
            print("2")
            if MOVE[3] == 1:
                print("3")
                return 31 #行き場のない駒はNG
        elif Turn == "G":
            print("4")
            if MOVE[3] == 9:
                print("5")
                return 32 #行き場のない駒はNG
            
    if MOVE[5] == "HOGE":
        print("6")
        if Turn == "S":
            print("7")
            if MOVE[3] == 1:
                print("8")
                return 33 #行き場のない駒はNG
        elif Turn == "G":
            print("9")
            if MOVE[3] == 9:
                print("10")
                return 34 #行き場のない駒はNG

    if MOVE[0] == MOVE[2]: #縦の移動
        print("11")
        for j in range(1, 9):
            print("12")
            if Turn == "S":
                print("13")
                if MOVE[1] == MOVE[3] + j:return 1 #上にj進む
            elif Turn == "G":
                print("14")
                if MOVE[1] == MOVE[3] - j:return 1 #下にj進む
    print("15")
    return 3

def Pawn(): #歩
    if MOVE[5] == "打":
        if Turn == "S":
            for j in range(8):
                if Board[MOVE[2]-1][j+1] == 80:return 0 #二歩はNG
            if MOVE[3] == 1:return 0 #行き場のない駒はNG  
        elif Turn == "G":
            for j in range(8):
                if Board[MOVE[2]-1][j] == -80:return 0 #二歩はNG
            if MOVE[3] == 9:return 0 #行き場のない駒はNG
        return 1
    
    if Turn == "S":
        if ((MOVE[3] == 1) and (MOVE[5] != "成")):return 0 #行き場のない駒はNG    
        if MOVE[0] == MOVE[2]: #縦の移動
            if MOVE[1] == MOVE[3] + 1:return 1
            
    elif Turn == "G":
        if ((MOVE[3] == 9) and (MOVE[5] != "成")):return 0 #行き場のない駒はNG
        if MOVE[0] == MOVE[2]: #縦の移動
            if MOVE[1] == MOVE[3] - 1:return 1
    return 0

def Warp_Check(): #敵または自分の駒をまたいで動かしていないか
    #移動が1マスなら間に駒が挟まることはない
    if ((MOVE[0]==MOVE[2]) and ((MOVE[1]-MOVE[3])==1)or((MOVE[1]-MOVE[3])==-1)):return 1 
    elif ((MOVE[1]==MOVE[3]) and ((MOVE[0]-MOVE[2])==1)or((MOVE[0]-MOVE[2])==-1)):return 1
    
    if MOVE[0] == MOVE[2]: #縦の移動(香、飛、龍)
        if (MOVE[1] - MOVE[3]) > 0: #前に進むとき
            for j in range(MOVE[1] - MOVE[3] - 1):
                print("間にある駒",Board[MOVE[0]-1][MOVE[1]-j-2])
                if Board[MOVE[0]-1][MOVE[1]-j-2] != 0:return 21
        elif (MOVE[1] - MOVE[3]) < 0: #後ろに進むとき
            for j in range(MOVE[3] - MOVE[1] - 1):
                print("間にある駒",Board[MOVE[0]-1][MOVE[1]+j])
                if Board[MOVE[0]-1][MOVE[1]+j] != 0:return 22
                    
    if MOVE[1] == MOVE[3]: #横の移動(飛、龍)
        if (MOVE[0] - MOVE[2]) > 0: #右に進むとき
            for j in range(MOVE[0] - MOVE[2] - 1):
                print("間にある駒",Board[MOVE[0]-j-2][MOVE[1]-1])
                if Board[MOVE[0]-j-2][MOVE[1]-1] != 0:return 23
        elif (MOVE[0] - MOVE[2]) < 0: #左に進むとき
            for j in range(MOVE[2] - MOVE[0] - 1):
                print("間にある駒",Board[MOVE[0]+j][MOVE[1]-1])
                if Board[MOVE[0]+j][MOVE[1]-1] != 0:return 24
                
    if(MOVE[0]-MOVE[2])==(MOVE[1] - MOVE[3]): #右上または左下への移動(角、馬)
        if (MOVE[0] - MOVE[2]) > 0: #右上に進むとき
            for j in range(MOVE[0] - MOVE[2] - 1):
                print("間にある駒",Board[MOVE[0]-j-2][MOVE[1]-j-2])
                if Board[MOVE[0]-j-2][MOVE[1]-j-2] != 0:return 25
        elif (MOVE[0] - MOVE[2]) < 0: #左下に進むとき
            for j in range(MOVE[2] - MOVE[0] - 1):
                print("間にある駒",Board[MOVE[0]+j][MOVE[1]+j])
                if Board[MOVE[0]+j][MOVE[1]+j] != 0:return 26
                
    if(MOVE[0]+MOVE[1])==(MOVE[2] + MOVE[3]): #左上または右下への移動(角、馬)
        if (MOVE[2] - MOVE[0]) > 0: #左上に進むとき
            for j in range(MOVE[2] - MOVE[0] - 1):
                print("間にある駒",Board[MOVE[0]-j][MOVE[1]-j-2])
                if Board[MOVE[0]-j][MOVE[1]-j-2] != 0:return 27
        elif (MOVE[2] - MOVE[0]) > 0: #右下に進むとき
            for j in range(MOVE[0] - MOVE[2] - 1):
                print("間にある駒",Board[MOVE[0]-j-2][MOVE[1]+j])
                if Board[MOVE[0]-j-2][MOVE[1]+j] != 0:return 28

    return 1

def Move_Piece(): #駒を動かす
    Piece_Get_Check()
    if Turn == "S":
        Board[MOVE[0]-1][MOVE[1]-1] = 0
        Board[MOVE[2]-1][MOVE[3]-1] = MOVE[4]
        if MOVE[5] == "打":
            Board[10][(MOVE[4]//10)-1] -= 1
    elif Turn == "G":
        Board[MOVE[0]-1][MOVE[1]-1] = 0
        Board[MOVE[2]-1][MOVE[3]-1] = MOVE[4] * -1
        if MOVE[5] == "打":
            Board[12][(MOVE[4]//10)-1] -= 1
    return Board

def Promote_Check(): #成れるなら1を、成れないなら0を返す
    if Turn == "S":
        if MOVE[4] % 10 == 1:return 0 #成駒はもう成れない
        elif ((MOVE[4] == 10) or (MOVE[4] == 40)): return 0 #玉と金も成れない
        elif ((MOVE[1] <= 3) or (MOVE[3] <= 3)):return 1
        else:return 0
    elif Turn == "G":
        if (MOVE[4] * -1) % 10 == 1:return 0 #成駒はもう成れない
        elif ((MOVE[4] == -10) or (MOVE[4] == -40)): return 0 #玉と金も成れない
        elif ((MOVE[1] >= 7) or (MOVE[3] >= 7)):return 1
        else:return 0


def Piece_Get_Check(): #移動先に敵の駒が合った場合、自分の持ち駒とする
    x = Board[MOVE[2]-1][MOVE[3]-1]
    if x != 0:
        if x < 0:
            x = x * -1
        X = (x // 10) - 1 #持ち駒管理の配列のどこにしまうか計算
        if Turn == "S":
            Board[10][X] += 1
        elif Turn == "G":
            Board[12][X] += 1
    

def Decision(): #敵玉を取っていたら1を、取っていなかったら0を返す
    if Board[10][0] == 1:return 1
    elif Board[12][0] == 1:return 1
    return 0

if msg_A == "あなたの勝ちです。あなたは先手になりました。":
    IPaddr_S = IPaddr_A #先手に送るものはAに送る
    print("先手は",client_name_A.decode("utf-8"),"さんです。")
    IPaddr_G = IPaddr_B #後手に送るものはBに送る
    print(" 後手は",client_name_B.decode("utf-8"),"さんです。")
elif msg_A == "あなたの負けです。あなたは後手になりました。":
    IPaddr_S = IPaddr_B #先手に送るものはBに送る
    print("先手は",client_name_B.decode("utf-8"),"さんです。")
    IPaddr_G = IPaddr_A #後手に送るものはAに送る
    print(" 後手は",client_name_A.decode("utf-8"),"さんです。")

while True:
    global Turn
    msg = "あなたの手を入力してください："
    
    #Senteの動き
    Turn = "S"
    sckt.sendto(msg.encode("utf-8"), IPaddr_S) #msg("あなたの手を入力してください。")の送信
    print("先手にmsgを送信しました。")
    
    Board_dumps = pickle.dumps(Board)
    sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
    print("先手にBoardを送信しました。")
    
    while True:
        client_move_S, IPaddr_S = sckt.recvfrom(BUFSIZE) #先手のmoveを受信
        client_move_S = client_move_S.decode("utf-8")
        print("先手から",client_move_S,"を受信しました。")
        Extract_Move(client_move_S) #入力から情報を取り出す
        print("入力から情報を取り出しました。")
        check = Motion_Correctness_Decision() #駒の動きは正しいか
        print("駒の動きが正しいか確認しました。")
        print("checkの状態：",check)
        if check != 1:
            print("駒の動きが間違っているようです。もう一度先手に入力してもらいます。")
            
            msg2 = "駒の動きが間違っています。もう一度、"
            sckt.sendto(msg2.encode("utf-8"), IPaddr_S)#"駒の動きが間違っています。もう一度、"を送信

            Board_dumps = pickle.dumps(Board)
            sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
            
            sckt.sendto(msg.encode("utf-8"), IPaddr_S) #"あなたの手を入力してください："を送信
            
            sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
        elif check == 1:
            print("駒の動きが合っていました。駒を動かします。")
            Move_Piece()
            msg2 = "駒の動きが合っていました。駒を動かします。"
            sckt.sendto(msg2.encode("utf-8"), IPaddr_S)#"駒の動きが間違っています。もう一度、"を送信
            Board_dumps = pickle.dumps(Board)
            sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
            break
        else:print("Error")

    if Decision() == 1:
        msg_winner = "先手の勝利！"
        sckt.sendto(msg_winner.encode("utf-8"), IPaddr_S)
        sckt.sendto(msg_winner.encode("utf-8"), IPaddr_G)
        print("先手の勝利！")
        
        Board_dumps = pickle.dumps(Board)
        sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
        sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
        break


    #Goteの動き
    Turn = "G"
    sckt.sendto(msg.encode("utf-8"), IPaddr_G) #msg("あなたの手を入力してください。")の送信
    print("後手にmsgを送信しました。")
    
    Board_dumps = pickle.dumps(Board)
    sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
    print("後手にBoardを送信しました。")
    
    while True:
        client_move_G, IPaddr_G = sckt.recvfrom(BUFSIZE) #先手のmoveを受信
        client_move_G = client_move_G.decode("utf-8")
        print("先手から",client_move_G,"を受信しました。")
        Extract_Move(client_move_G) #入力から情報を取り出す
        print("入力から情報を取り出しました。")
        check = Motion_Correctness_Decision() #駒の動きは正しいか
        print("駒の動きが正しいか確認しました。")
        print("checkの状態：",check)
        if check != 1:
            print("駒の動きが間違っているようです。もう一度先手に入力してもらいます。")
            
            msg2 = "駒の動きが間違っています。もう一度、"
            sckt.sendto(msg2.encode("utf-8"), IPaddr_G)#"駒の動きが間違っています。もう一度、"を送信

            Board_dumps = pickle.dumps(Board)
            sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
            
            sckt.sendto(msg.encode("utf-8"), IPaddr_G) #"あなたの手を入力してください："を送信
            
            sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
        elif check == 1:
            print("駒の動きが合っていました。駒を動かします。")
            Move_Piece()
            msg2 = "駒の動きが合っていました。駒を動かします。"
            sckt.sendto(msg2.encode("utf-8"), IPaddr_G)#"駒の動きが間違っています。もう一度、"を送信
            Board_dumps = pickle.dumps(Board)
            sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
            break
        else:print("Error")

    if Decision() == 1:
        msg_winner = "後手の勝利！"
        sckt.sendto(msg_winner.encode("utf-8"), IPaddr_S)
        sckt.sendto(msg_winner.encode("utf-8"), IPaddr_G)
        print("後手の勝利！")
        
        Board_dumps = pickle.dumps(Board)
        sckt.sendto(Board_dumps, IPaddr_S) #Boardの送信
        sckt.sendto(Board_dumps, IPaddr_G) #Boardの送信
        break


print("プログラム終了")

sckt.close()
