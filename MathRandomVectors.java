/*
 * MathRandomVectors.java
 *
 * Purpose: generate ground-truth Java PRNG vectors for break_java_Math_random.py.
 * Inputs: optional args: <mode> <count> where mode is "seeded" (new Random(1337))
 *         or "math" (Math.random()), count defaults to 8/10.
 * Outputs: one double per line in Java's round-tripping Double.toString() form,
 *          followed by raw IEEE-754 bits in a comment.
 * Origin: session 2026-12, used to validate the Z3 nextDouble model against
 *         OpenJDK 17.
 */
import java.util.Random;

public class MathRandomVectors {
    public static void main(String[] args) {
        String mode = args.length > 0 ? args[0] : "all";
        int count = args.length > 1 ? Integer.parseInt(args[1]) : 10;

        if (mode.equals("all") || mode.equals("seeded")) {
            System.out.println("== new Random(1337) nextDouble ==");
            Random r = new Random(1337L);
            for (int i = 0; i < count; i++) {
                double d = r.nextDouble();
                System.out.printf("%s   | bits=%016x%n", Double.toString(d),
                        Double.doubleToRawLongBits(d));
            }
        }
        if (mode.equals("all") || mode.equals("math")) {
            System.out.println("== Math.random() ==");
            for (int i = 0; i < count; i++) {
                double d = Math.random();
                System.out.printf("%s   | bits=%016x%n", Double.toString(d),
                        Double.doubleToRawLongBits(d));
            }
        }
    }
}
