#Baekjoon Q. 1912 부분합
import sys
length = sys.stdin.readline().rstrip()

length = 10
strnumlist = "10 -4 3 1 5 6 -35 12 21 -1"
strnumlist = "2 1 -4 3 4 -4 6 5 -5 1"
strnumlist = "-1 -2 -3 -4 -5"
strnumlist = sys.stdin.readline().rstrip()
numlist =list(map(int, strnumlist.split(" ")))

maxnum = -1000

tempval = 0
for i in range(0,len(numlist)):
    tempval += numlist[i]
    if tempval > maxnum :
        maxnum = tempval
    if tempval < 0 :
        tempval = 0
print(maxnum)

