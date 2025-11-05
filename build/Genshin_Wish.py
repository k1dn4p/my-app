import random
#int단위로 1000
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import vlc
import time

# VLC 인스턴스 생성
player = vlc.MediaPlayer("./Genshin/short_ssr.mp4")





class Wish:
    def __init__(self):
        self.no_sr_count = 0
        self.no_ssr_count = 0
        self.cumul_ssr_mang = 0
        self.cumul_ssr_pickup =0
        self.cumul_sr = 0
        self.cumul_r = 0
        self.total_cnt = 0
        self.rate_ssr_default = 6
        self.rate_sr_default = 51
        self.no_pick_up_count = 0
        self.player =vlc.MediaPlayer("./Genshin/short_ssr.mp4")
        self.cumul_cash = 0
        self.cumul_wishcount = 0
        self.wish_video=True
        self.wish_result_summary=True
        self.wish_comment=True
    def Wish_Fixed_Count(self,j, wish_print=False,wish_video=True):
        #정해진 횟수만큼 기원합니다.
        # i=int(input("뽑을 횟수를 정해주세요"))

        base_cumul_ssr_mang = self.cumul_ssr_mang
        base_cumul_ssr_pickup = self.cumul_ssr_pickup
        base_cumul_sr = self.cumul_sr
        if wish_video==False:
            self.wish_video=False
        else:
            self.wish_video=True

        #뽑기에 따른 count 조정
        for i in range(1,j+1):
            rate_ssr = max(self.rate_ssr_default, self.rate_ssr_default + (self.no_ssr_count - 72) * 60)
            # ssr의 경우 73회 노카운트부터 확률업
            rate_sr = max(self.rate_sr_default, self.rate_sr_default + (self.no_sr_count - 7) * 510)
            #8회 노카운트부터 확률업
            varint = random.randint(1,1000)
            if varint < rate_ssr:
                #5성당첨시
                pickupint = random.randint(1,1000)
                if self.no_pick_up_count==1:
                    if wish_print:
                        print("☆★☆★☆★픽업 5성 획득★☆★☆★☆")
                    if self.wish_comment==True:
                        print("현재 {}(누적 {})뽑기에서 5성 등장!".format(i,self.no_ssr_count+1))
                    if self.wish_video:
                        self.player.play()
                        time.sleep(6)  # 동영상 길이에 맞게 시간 설정
                        self.player.stop()
                        self.image_files = ['./Genshin/실로닌.png']  # 예시 이미지 파일 리스트
                        self.show_images(self.image_files)
                    self.cumul_ssr_pickup += 1
                    self.no_pick_up_count=0
                elif pickupint <=500:
                    if wish_print:
                        print("☆★☆★☆★랜덤 5성 획득★☆★☆★☆")
                    if self.wish_comment == True:
                        print("현재 {}(누적 {})뽑기에서 5성 등장!".format(i,self.no_ssr_count + 1))
                    if self.wish_video:
                        mang_ssr_list = ["각청", "다이루크", "데히야", "모나", "진", "치치", "타이나리"]
                        mang_ssr = "./Genshin/" + mang_ssr_list[random.randint(0, 6)] + ".PNG"
                        self.player.play()
                        time.sleep(6)  # 동영상 길이에 맞게 시간 설정
                        self.player.stop()
                        self.image_files = [mang_ssr]  # 예시 이미지 파일 리스트
                        self.show_images(self.image_files)

                    self.cumul_ssr_mang += 1
                    self.no_pick_up_count+=1
                else:
                    if wish_print:
                        print("☆★☆★☆★픽업 5성 획득★☆★☆★☆")
                    if self.wish_comment == True:
                        print("현재 {}(누적 {})뽑기에서 5성 등장!".format(i,self.no_ssr_count +1))
                    if self.wish_video:
                        self.player.play()
                        time.sleep(6)  # 동영상 길이에 맞게 시간 설정
                        self.player.stop()
                        self.image_files = ['./Genshin/실로닌.PNG']  # 예시 이미지 파일 리스트
                        self.show_images(self.image_files)

                    self.cumul_ssr_pickup += 1
                    self.no_pick_up_count = 0
                self.no_ssr_count = 0

            elif varint < (rate_ssr+rate_sr):
                if wish_print:
                    print("☆★ 4성획득 ★☆")
                self.no_ssr_count+=1
                self.no_sr_count=0
                self.cumul_sr+=1
            else:
                if wish_print:
                    print("3성획득ㅠㅠ")
                self.no_sr_count+=1
                self.no_ssr_count+=1
                self.cumul_r +=1
            if wish_print:
                print("변수값 : {} , 5성확률 : {}%, 4성 확률 : {}%, 누적5성(픽뚫) : {} , 누적5성(픽업) : {} 누적4성 : {}, 누적3성:{} 5성못뽑카운트 : {}, 4성못뽑카운트 : {}".
                      format(varint,rate_ssr / 10,rate_sr / 10,self.cumul_ssr_mang, self.cumul_ssr_pickup, self.cumul_sr, self.cumul_r ,self.no_ssr_count, self.no_sr_count))

        crt_ssr_mang = self.cumul_ssr_mang - base_cumul_ssr_mang
        crt_ssr_pickup = self.cumul_ssr_pickup - base_cumul_ssr_pickup
        crt_sr = self.cumul_sr - base_cumul_sr
        self.cumul_wishcount += i
        if self.wish_result_summary == True:
            print("이번 {}회 뽑기 결과 : 5성 합계 {}개, 5성(픽뚫) {}개, 5성(픽업) {}개, 4성 {}개".format
                  (i, crt_ssr_mang + crt_ssr_pickup, crt_ssr_mang, crt_ssr_pickup, crt_sr))
            print("누적 {}회 뽑기 결과 : 5성 합계 {}개, 5성(픽뚫) {}개, 5성(픽업) {}개, 4성 {}개".format
                  (self.cumul_wishcount, self.cumul_ssr_mang + self.cumul_ssr_pickup, self.cumul_ssr_mang, self.cumul_ssr_pickup, self.cumul_sr))
            print("누적 뽑기 횟수 : {}, 누적 금액 : {}".format(self.cumul_wishcount, self.cumul_cash))
        #sr의 경우 9회차부터 확률업

    def show_images(self, image_files, delay=2):
        #이미지를 보여주기 위한 서브함수
        for image_file in image_files:
            img = mpimg.imread(image_file)  # 이미지 읽기
            plt.figure(figsize=(12,8))
            plt.imshow(img)  # 이미지 보여주기
            plt.axis('off')  # 축을 없앰
            plt.draw()  # 화면 업데이트
            plt.pause(delay)  # delay 동안 이미지 표시
            plt.clf()  # 현재 이미지 삭제 후 다음 이미지 준비
            plt.close()
    def Wish_fixed_cash(self, cash, os="Apple", first=True, wish_video=True):
        #정해진금액만큼소환합니다.
        if wish_video==False:
            self.wish_video=False
        else:
            self.wish_video=True
        # cash=200000
        first_cash=0
        if os =="Apple":
            if first == True:
                first_cash = 141000
            first_ratio = 141000 / 12800 * 160
            if cash >= 141000:
                ratio = 141000 / 8000 * 160
            elif cash >= 75000:
                ratio = 75000 / 3880 * 160
            else:
                ratio = 44000 / (1980+260) * 160
            wish_cnt = round( (min(cash,first_cash)/first_ratio) + (max(0, cash-first_cash)/ratio))
        elif os=="Android":
            if first == True:
                first_cash = 119000
            ratio = 119000 / 8000 * 160
            first_ratio = 119000 / 12800 * 160
            wish_cnt=round( (min(cash,first_cash) / first_ratio) + (max(0, cash-first_cash)/ratio))
        if self.wish_comment==True:
            print("{}원으로 {}회 기원합니다.".format(cash, wish_cnt))
        self.cumul_cash +=cash
        self.Wish_Fixed_Count(wish_cnt,wish_video=wish_video)
    def Wish_till_pickup(self, target_pickup_count,wish_video=True):
        target_total_pickup_count = self.cumul_ssr_pickup + target_pickup_count
        if self.wish_comment == True:
            print("{}회 뽑을때까지 1뽑을 실행합니다.".format(target_pickup_count))
            print("누적기준 {}회 뽑을때까지 1뽑을 실행합니다.".format(target_total_pickup_count))

        while self.cumul_ssr_pickup < target_total_pickup_count:
            self.Wish_fixed_cash(cash=2820, first=False,wish_video=wish_video)
        if self.wish_comment == True:
            print("누적 {}회 뽑기 결과 : 5성 합계 {}개, 5성(픽뚫) {}개, 5성(픽업) {}개, 4성 {}개".format
                  (self.cumul_wishcount, self.cumul_ssr_mang + self.cumul_ssr_pickup, self.cumul_ssr_mang,
                   self.cumul_ssr_pickup, self.cumul_sr))
        print("누적 뽑기 횟수 : {}, 누적 금액 : {}".format(self.cumul_wishcount, self.cumul_cash))

    # def Wish_Fixed_Counts(self)

hh_truck=round((1980+260)/160)
h_truck = round(3880/160)
truck = round(8080/160)
first_truck = truck*2

for _ in range(0,10):
    HeeKyung_Wish = Wish()
    HeeKyung_Wish.Wish_Fixed_Count(hh_truck)
    HeeKyung_Wish.Wish_Fixed_Count(h_truck)
    HeeKyung_Wish.Wish_Fixed_Count(truck)
    HeeKyung_Wish.no_ssr_count=10
    HeeKyung_Wish.no_pick_up_count=1
    HeeKyung_Wish.Wish_Fixed_Count(10000000,wish_video=False)
    HeeKyung_Wish.Wish_Fixed_Count(10,wish_print=True)
    HeeKyung_Wish.Wish_fixed_cash(141000, os="Apple", first=False,wish_video=True)
    HeeKyung_Wish.Wish_fixed_cash(75000, os="Apple", first=False)
    HeeKyung_Wish.Wish_fixed_cash(44000, os="Apple", first=False,wish_video=True)
    HeeKyung_Wish.Wish_fixed_cash(3500, os="Apple", first=False,wish_video=True)

HeeKyung_Wish.cumul_sr

pickup_count_list = []
cash_list = []
mang_list= []
for _ in range(500):
    HeeKyung_Wish = Wish()
    HeeKyung_Wish.no_ssr_count=10
    HeeKyung_Wish.cumul_wishcount=10
    HeeKyung_Wish.wish_result_summary=False
    HeeKyung_Wish.wish_comment=False
    HeeKyung_Wish.Wish_till_pickup(2, False)
    pickup_count_list.append(HeeKyung_Wish.cumul_wishcount)
    cash_list.append(HeeKyung_Wish.cumul_cash)
    mang_list.append(HeeKyung_Wish.cumul_ssr_mang)
print("평균 뽑기 횟수 : {} , 평균 사용 금액 : {}, 평균 픽뚫횟수 : {}".format(
    sum(pickup_count_list)/len(pickup_count_list)-40 , sum(cash_list)/len(cash_list) , sum(mang_list)/len(mang_list)))
max(cash_list)
max(pickup_count_list)
min(cash_list)
min(pickup_count_list)

HeeKyung_Wish.Wish_fixed_cash(75000, os="Apple", first=False)

calc_wish = Wish()
calc_wish.Wish_fixed_cash(1000000,wish_video=False)


