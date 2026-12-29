package com.itdai.homework.work5;

public class VipUser extends User {
    private String level;

    public VipUser(String level) {
        this.level = level;
    }

    public VipUser(String passWord, String userName, String level) {
        super(passWord, userName);
        this.level = level;
    }

    public VipUser() {
    }

    @Override
    public String toString() {
        return super.toString() + ", level='" + level + '\'';
    }
}
