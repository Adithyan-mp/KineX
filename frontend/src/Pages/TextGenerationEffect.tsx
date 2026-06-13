import * as React from "react";
import { motion, useAnimate, stagger } from "motion/react";

const cn = (...classes: (string | undefined)[]) =>
  classes.filter(Boolean).join(" ");

type TextGenerateEffectProps = Omit<
  React.ComponentProps<"div">,
  "children"
> & {
  words: string;
  filter?: boolean;
  duration?: number;
  staggerDelay?: number;
  repeat?: boolean;
  repeatDelay?: number;
};

function TextGenerateEffect({
  words,
  className,
  filter = true,
  duration = 0.5,
  staggerDelay = 0.2,
  repeat = false,
  repeatDelay = 2,
  ...props
}: TextGenerateEffectProps) {
  const [scope, animate] = useAnimate();

  const wordsArray = React.useMemo(() => words.split(" "), [words]);

  React.useEffect(() => {
    let mounted = true;

    const runAnimation = async () => {
      while (mounted) {
        // Reset all words
        await animate(
          "span",
          {
            opacity: 0,
            filter: filter ? "blur(100px)" : "none",
          },
          {
            duration: 0,
          }
        );

        // Allow DOM update
        await new Promise((resolve) => setTimeout(resolve, 50));

        // Animate words in
        await animate(
          "span",
          {
            opacity: 1,
            filter: filter ? "blur(0px)" : "none",
          },
          {
            duration,
            delay: stagger(staggerDelay),
          }
        );

        // Stop after one run if repeat is false
        if (!repeat) {
          break;
        }

        // Wait before restarting
        await new Promise((resolve) =>
          setTimeout(resolve, repeatDelay * 1000)
        );
      }
    };

    runAnimation();

    return () => {
      mounted = false;
    };
  }, [
    animate,
    duration,
    filter,
    staggerDelay,
    repeat,
    repeatDelay,
  ]);

  return (
    <div
      className={cn("font-bold", className)}
      data-slot="text-generate-effect"
      {...props}
    >
      <motion.div ref={scope}>
        {wordsArray.map((word, idx) => (
          <motion.span
            key={`${word}-${idx}`}
            className="opacity-0 will-change-transform will-change-opacity will-change-filter"
            style={{
              filter: filter ? "blur(100px)" : "none",
            }}
          >
            {word}{" "}
          </motion.span>
        ))}
      </motion.div>
    </div>
  );
}

export { TextGenerateEffect };
export default TextGenerateEffect;