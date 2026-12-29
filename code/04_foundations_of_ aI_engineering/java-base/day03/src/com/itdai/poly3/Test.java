package com.itdai.poly3;

public class Test {
    public static void main(String[] args) {

        sports(new Student());
        sports(new Teacher());

    }

    public static void sports(Person p){
        System.out.println("run！！！");
        p.run();
        if (p instanceof Student){
            Student s = (Student) p;
            s.playGame();
        }
        System.out.println("sports over！！！");
        System.out.println("=".repeat(33));
    }
}
