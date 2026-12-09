function y = normpdf(x, m, s)
% shim (Octave lacks the statistics package here): standard normal density
y = exp(-0.5*((x - m)./s).^2)./(s.*sqrt(2*pi));
end
