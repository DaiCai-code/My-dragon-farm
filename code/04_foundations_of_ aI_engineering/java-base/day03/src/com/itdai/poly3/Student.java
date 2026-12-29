package com.itdai.poly3;

public class Student extends Person{

    @Override
    public void run(){
        System.out.println("学生跑步，跑的飞快~~~");
    }

    public void playGame(){
        System.out.println("学生在打瓦，玩的很开心~~~");
    }
}
