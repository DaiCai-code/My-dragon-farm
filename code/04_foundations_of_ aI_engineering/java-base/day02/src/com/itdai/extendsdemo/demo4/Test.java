package com.itdai.extendsdemo.demo4;

public class Test {
    public static void main(String[] args) {
        Student student1 = new Student("郑州大学", 1, "计算机科学");
        Student student2 = new Student("郑州大学", 1, "计算机科学");
        System.out.println(student1);
        System.out.println(student2);
        System.out.println(student1.equals(student2));

        Student student3 = new Student("张三", 18, "郑州大学", 1, "计算机科学");
        System.out.println(student3);
        Student student4 = new Student("李四", 19, "郑州大学", 3, "软件工程");
        System.out.println(student4);
        System.out.println(student3.equals(student4));



    }
}
