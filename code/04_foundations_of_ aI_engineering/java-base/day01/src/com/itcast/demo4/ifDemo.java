package com.itcast.demo4;
/*
    通过if实现多条件判断：判断成绩，不同分数层级，输出不同结果
* */
public class ifDemo {
    public static void main(String[] args) {
        int score = 0;

        if (score >= 90) {
            System.out.println("优秀");
        } else if (score >= 80) {
            System.out.println("良好");
        } else if (score >= 70) {
            System.out.println("中等");
        } else if (score >= 60) {
            System.out.println("及格");
        } else {
            System.out.println("不及格");
        }

    }
}
