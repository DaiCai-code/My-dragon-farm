package com.itcast.demo3;

// 求三位数的水仙花数

public class shuixianhua {
    public static void main(String[] args) {
        int num = 153;
        int ge = num % 10;
        int shi = num / 10 % 10;
        int bai = num / 100;
        int sum = ge * ge * ge + shi * shi * shi + bai * bai * bai;
        if (sum == num) {
            System.out.println(num + " 是水仙花数");
        } else {
            System.out.println(num + " 不是水仙花数");
        }
//        int sum = 0;
//        int temp = num;
//        while (temp != 0) {
//            int digit = temp % 10;
//            sum += digit * digit * digit;
//            temp /= 10;
//        }
//        if (sum == num) {
//            System.out.println(num + " 是水仙花数");
//        } else {
//            System.out.println(num + " 不是水仙花数");
//        }
    }
}
