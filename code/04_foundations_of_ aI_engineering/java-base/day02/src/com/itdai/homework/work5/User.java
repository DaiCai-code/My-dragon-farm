package com.itdai.homework.work5;

public class User {
    private String userName;
    private String passWord;

    public User() {
    }

    public User(String passWord, String userName) {
        this.passWord = passWord;
        this.userName = userName;
    }

    @Override
    public String toString() {
        return "User{" +
                "userName='" + userName + '\'' +
                ", passWord='" + passWord + '\'' +
                '}';
    }
}
