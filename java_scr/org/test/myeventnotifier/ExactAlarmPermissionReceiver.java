package org.test.myeventnotifier;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class ExactAlarmPermissionReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        // Этот метод вызывается, когда пользователь меняет разрешение.
        // Можно оставить пустым, главное — зарегистрировать receiver в манифесте.
    }
}