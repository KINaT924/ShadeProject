using System;

/// <summary>
/// 큰 숫자를 K, M, B, T 단위로 줄여서 UI 밖으로 튀어나가지 않게 하는 스크립트
/// 1,000 미만은 그대로, 그 이상은 100 미만이면 소수 한 자리, 100 이상이면 정수 (예: 12.3K, 234K, 4.5M)
/// 반올림하면 999.95K가 1000K가 되므로 내림으로 자름
/// </summary>

public static class NumFormat
{
    static readonly string[] units = { "", "K", "M", "B", "T", "Q" };     // 1000배씩 커지는 단위

    // 숫자를 단위 붙은 짧은 글자로 바꿈
    public static string Short(double v)
    {
        if (v < 1000)
            return Math.Floor(v).ToString("0");

        int u = 0;
        while (v >= 1000 && u < units.Length - 1)
        {
            v /= 1000;
            u++;
        }

        if (v < 100)
            return (Math.Floor(v * 10) / 10).ToString("0.#") + units[u];
        return Math.Floor(v).ToString("0") + units[u];
    }
}
